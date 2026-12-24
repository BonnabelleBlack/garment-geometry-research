"""Extract coarse transparent placement silhouettes from the two official ZIPs.

Samples each PNG alpha mask once with Pillow at a maximum side of 800 px, finds
8-connected transparent regions with run-length labeling, and writes compressed
row spans plus a review overview. No full-size output rasters are created.
"""
from __future__ import annotations
import hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
MAX_SIDE=800
ALPHA_THRESHOLD=128
SOURCES=[
 ('320-sweatshirt.zip','allover_print_unisex_sweatshirt_front_template.png','sweatshirt','front'),
 ('320-sweatshirt.zip','allover_print_unisex_sweatshirt_back_template.png','sweatshirt','back'),
 ('320-sweatshirt.zip','allover_print_unisex_sweatshirt_left_sleeve_template.png','sweatshirt','wearer_left_sleeve'),
 ('320-sweatshirt.zip','allover_print_unisex_sweatshirt_right_sleeve_template.png','sweatshirt','wearer_right_sleeve'),
 ('388-hoodie.zip','hoodie_front_template.png','hoodie','front'),
 ('388-hoodie.zip','hoodie_back_template.png','hoodie','back'),
 ('388-hoodie.zip','hoodie_left_sleeve_template.png','hoodie','wearer_left_sleeve'),
 ('388-hoodie.zip','hoodie_right_sleeve_template.png','hoodie','wearer_right_sleeve'),
 ('388-hoodie.zip','hoodie_hood_template.png','hoodie','hood_layout'),
 ('388-hoodie.zip','hoodie_front_pocket_template.png','hoodie','front_pocket'),
]

def components(mask):
    """8-connected components from horizontal runs; return area, bbox, row spans."""
    parent=[]; runs=[]; prev=[]
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        a=find(a); b=find(b)
        if a!=b: parent[b]=a
    for y,row in enumerate(mask):
        edge=np.flatnonzero(np.diff(np.r_[False,row,False].astype(np.int8)))
        curr=[]
        for x0,x1 in zip(edge[::2],edge[1::2]):
            x0=int(x0); x1=int(x1); idx=len(parent); parent.append(idx)
            runs.append((y,x0,x1,idx)); curr.append((x0,x1,idx))
            for p0,p1,pidx in prev:
                if p1>=x0 and p0<=x1:
                    union(idx,pidx)
        prev=curr
    found={}
    for y,x0,x1,idx in runs:
        root=find(idx); c=found.setdefault(root,{'area':0,'bbox':[x0,y,x1,y+1],'rows':{}})
        c['area']+=x1-x0; b=c['bbox']; b[0]=min(b[0],x0); b[1]=min(b[1],y); b[2]=max(b[2],x1); b[3]=max(b[3],y+1)
        c['rows'].setdefault(y,[]).append((x0,x1))
    return sorted(found.values(),key=lambda c:(c['bbox'][1],c['bbox'][0]))

def classify(group, orientation, comp, rank):
    x0,y0,x1,y1=comp['bbox']; cx=(x0+x1)/2
    if group=='sweatshirt' and orientation in ('front','back') and y1<comp['_height']*.1:
        return 'collar','collar_panel','top_band_above_torso'
    if orientation=='hood_layout':
        row='inside_hood' if (y0+y1)/2<MAX_SIDE/2 else 'outside_hood'
        col='left' if cx<MAX_SIDE/2 else 'right'
        return 'hood',f'{row}_panel_{col}',f'{row}_{col}_in_guide'
    if orientation=='front_pocket': return 'pocket','front_pocket_panel','center_in_guide'
    h=comp['_height']
    if orientation.endswith('sleeve'):
        if y0>h*.68: return 'trim','cuff_panel','lower_in_guide'
        return 'main','sleeve_panel',orientation
    if y0>h*.68:
        return 'trim','lower_band_panel',f'lower_band_in_guide_{rank}'
    return 'main',f'{orientation}_body_panel',orientation

def compressed_spans(comp, garment, orientation, kind):
    """Compress row intervals; bridge small raster marks, retain meaningful openings."""
    b=comp['bbox']; rows=comp['rows']; sequence=[]; center=(b[0]+b[2])/2
    neck_open = kind == 'main' and orientation in ('front', 'back')
    for y in range(b[1],b[3]):
        intervals=sorted(rows.get(y,[]))
        if not intervals: continue
        # Outer-envelope spans discard interior letters and dashed construction
        # marks. The only deliberate interior opening retained is the centered
        # neck notch at the top of front/back body panels.
        merged=[]
        if neck_open and any(x0 <= center < x1 for x0, x1 in intervals):
            neck_open = False
        if neck_open:
            left=[v for v in intervals if (v[0]+v[1])/2<center]
            right=[v for v in intervals if (v[0]+v[1])/2>=center]
            if left and right:
                lx0=min(v[0] for v in left); lx1=max(v[1] for v in left)
                rx0=min(v[0] for v in right); rx1=max(v[1] for v in right)
                if rx0 > lx1:
                    merged=[[lx0,lx1],[rx0,rx1]]
        if not merged:
            merged=[[min(v[0] for v in intervals),max(v[1] for v in intervals)]]
        row_value=[tuple(v) for v in merged]
        if sequence and sequence[-1][2]==row_value and sequence[-1][1]==y:
            sequence[-1][1]=y+1
        else: sequence.append([y,y+1,row_value])
    return sequence

def span_mask(shape, size):
    mask=Image.new('L',size,0); draw=ImageDraw.Draw(mask)
    for y0,y1,intervals in shape['row_spans_grid_y0_y1_intervals_x0_x1']:
        for y in range(y0,y1):
            for x0,x1 in intervals:
                draw.rectangle((x0,y,x1-1,y),fill=255)
    return mask

def mask_boundary(mask):
    """Return a 4-neighbor inner-edge boundary mask, treating outside as empty."""
    a=np.asarray(mask)>0
    eroded=np.zeros_like(a)
    eroded[1:-1,1:-1]=a[1:-1,1:-1]&a[:-2,1:-1]&a[2:,1:-1]&a[1:-1,:-2]&a[1:-1,2:]
    return Image.fromarray(((a&~eroded)*255).astype(np.uint8),'L')

def main():
    docs=[]; overview_tiles=[]
    for archive_name,member,garment,orientation in SOURCES:
        with zipfile.ZipFile(ROOT/'originals'/archive_name) as z:
            raw=z.read(member)
        digest=hashlib.sha256(raw).hexdigest()
        image=Image.open(io.BytesIO(raw)).convert('RGBA'); source_w,source_h=image.size
        image.thumbnail((MAX_SIDE,MAX_SIDE),Image.Resampling.NEAREST)
        sampled=np.asarray(image)
        alpha=sampled[:,:,3]
        # The printable artwork piece area is transparent in these templates.
        # Opaque white and colored guide marks are excluded; alpha holes inside
        # each piece are filled only in its row-span envelope below.
        mask=alpha<ALPHA_THRESHOLD
        mh,mw=mask.shape; sx=source_w/mw; sy=source_h/mh
        comps=components(mask)
        # Threshold rejects logos, type, dimensions, and tiny guide marks. A
        # position check also keeps the sweatshirt chest logo above its body.
        selected=[c for c in comps if c['area']>=mask.size*.03 or
                  (garment=='sweatshirt' and orientation in ('front','back') and
                   c['bbox'][3]<mh*.1 and c['area']>=mask.size*.015)]
        # The sweatshirt body sheets draw one broad hem/ribbing rectangle with
        # a fold guide across it. That opaque guide row splits the alpha mask
        # into two adjacent components; merge the pair into one band panel.
        if garment=='sweatshirt' and orientation in ('front','back'):
            bands=sorted([c for c in selected if c['bbox'][1]>mh*.68],key=lambda c:c['bbox'][1])
            if len(bands)==2:
                a,b=bands; ax0,ay0,ax1,ay1=a['bbox']; bx0,by0,bx1,by1=b['bbox']
                if abs(ax0-bx0)<=2 and abs(ax1-bx1)<=2 and 0<=by0-ay1<=2:
                    a['area']+=b['area']; a['bbox']=[min(ax0,bx0),ay0,max(ax1,bx1),max(ay1,by1)]
                    # The verified single waistband continues through its printed fold mark.
                    for row in range(ay1, by0):
                        a['rows'][row] = [(max(ax0, bx0), min(ax1, bx1))]
                    for y,intervals in b['rows'].items(): a['rows'].setdefault(y,[]).extend(intervals)
                    selected.remove(b)
        # Hood has four similarly-sized pieces; the usual area rule retains all.
        for c in selected: c['_height']=mh
        selected.sort(key=lambda c:(c['bbox'][1],c['bbox'][0]))
        shapes=[]; counters={}
        for c in selected:
            x0,y0,x1,y1=c['bbox']
            # trim bands/cuffs sit in lower guide rows; main panels above.
            rank=counters.get('trim',0)+1
            kind,name,layout=classify(garment,orientation,c,rank)
            if kind=='trim': counters['trim']=rank
            spans=compressed_spans(c,garment,orientation,kind)
            envelope=sum((y1-y0)*sum(x1-x0 for x0,x1 in intervals) for y0,y1,intervals in spans)
            shape={
                'piece_group':kind,'piece_name':name,'guide_layout_position':layout,
                'sampled_bbox_grid_px':[x0,y0,x1,y1],
                'approx_source_bbox_px':[round(x0*sx,2),round(y0*sy,2),round(x1*sx,2),round(y1*sy,2)],
                'transparent_component_sample_cells':c['area'],
                'row_envelope_sample_cells':envelope,
                'transparent_coverage_of_row_envelope':round(c['area']/envelope,4) if envelope else None,
                'row_spans_grid_y0_y1_intervals_x0_x1':spans,
            }
            shapes.append(shape)
        doc={
            'garment':garment,'panel_orientation_from_member_name':orientation,'archive':archive_name,'member':member,
            'source_png_sha256':digest,'source_canvas_px':[source_w,source_h],
            'sample_grid_px':[mw,mh],'source_pixels_per_sample_cell_xy':[round(sx,6),round(sy,6)],
            'boundary_sampling_error_estimate_px_xy':[round(sx,2),round(sy,2)],
            'sampling':'Pillow nearest-neighbor resize of alpha channel, longest side <= 800; transparent alpha < 128 is placement-region candidate',
            'candidate_component_filter':f'8-connected components >= 3% of sampled grid area ({mask.size*.03:.0f} cells), plus centered upper sweatshirt components >=1.5% and fully within y<10% of sheet; small disconnected type/guide artifacts rejected',
            'shapes':shapes,
        }
        docs.append(doc)
        # Composite sampled row-span masks over a lightly tinted, alpha-composited
        # guide so each outline includes the true raster top/bottom edges.
        preview=image.copy(); preview.thumbnail((290,290),Image.Resampling.LANCZOS)
        base=Image.new('RGBA',preview.size,'#f6f7f7'); base.alpha_composite(preview)
        canvas=Image.new('RGB',(300,300),'white'); ox=(300-preview.width)//2; oy=(300-preview.height)//2
        canvas.paste(base.convert('RGB'),(ox,oy))
        colors={'main':(235,55,45),'collar':(245,145,20),'trim':(35,118,230),'hood':(184,42,185),'pocket':(20,145,85)}
        for shape in shapes:
            color=colors[shape['piece_group']]
            mask=span_mask(shape,(mw,mh)).resize(preview.size,Image.Resampling.NEAREST)
            tint=Image.new('RGBA',preview.size,color+(52,)); tint.putalpha(mask.point(lambda v:(v*52)//255))
            base.alpha_composite(tint)
            edge=mask_boundary(mask).filter(ImageFilter.MaxFilter(3))
            outline=Image.new('RGBA',preview.size,color+(0,)); outline.putalpha(edge)
            base.alpha_composite(outline)
        canvas.paste(base.convert('RGB'),(ox,oy))
        overview_tiles.append((member,canvas,shapes))
        print(f'{member}: {len(shapes)} candidates; grid {mw}x{mh}; scale {sx:.2f}x{sy:.2f} source px/cell; {digest}')
        for shape in shapes: print(' ',shape['piece_group'],shape['piece_name'],shape['approx_source_bbox_px'],'coverage',shape['transparent_coverage_of_row_envelope'])
    (HERE/'silhouette-geometry.json').write_text(json.dumps({'method':'Coarse transparent placement-region masks from guide PNG alpha; not manufacturing seam geometry.','alpha_threshold_lt':ALPHA_THRESHOLD,'max_sample_side_px':MAX_SIDE,'panels':docs},indent=2)+'\n',encoding='utf8')
    # overview layout 5 columns x 2 rows with concise panel titles
    tile_w,tile_h=330,380; out=Image.new('RGB',(5*tile_w,2*tile_h),'#eeeeee'); d=ImageDraw.Draw(out)
    titles={
        'allover_print_unisex_sweatshirt_front_template.png':'Sweatshirt · Front',
        'allover_print_unisex_sweatshirt_back_template.png':'Sweatshirt · Back',
        'allover_print_unisex_sweatshirt_left_sleeve_template.png':'Sweatshirt · Wearer-left sleeve',
        'allover_print_unisex_sweatshirt_right_sleeve_template.png':'Sweatshirt · Wearer-right sleeve',
        'hoodie_front_template.png':'Hoodie · Front','hoodie_back_template.png':'Hoodie · Back',
        'hoodie_left_sleeve_template.png':'Hoodie · Wearer-left sleeve',
        'hoodie_right_sleeve_template.png':'Hoodie · Wearer-right sleeve',
        'hoodie_hood_template.png':'Hoodie · Inside / outside hood',
        'hoodie_front_pocket_template.png':'Hoodie · Front pocket',
    }
    for i,(member,tile,shapes) in enumerate(overview_tiles):
        x=(i%5)*tile_w; y=(i//5)*tile_h
        out.paste(tile,(x+15,y+40))
        d.text((x+10,y+12),titles[member],fill='black')
    # legend
    d=ImageDraw.Draw(out); yy=2*tile_h-20
    for label,color,x in [('main',(235,55,45),20),('collar',(245,145,20),145),('trim / cuff',(35,118,230),275),('hood',(184,42,185),455),('pocket',(20,145,85),565)]:
        d.line((x,yy,x+18,yy),fill=color,width=4); d.text((x+22,yy-7),label,fill='black')
    out.save(HERE/'silhouette-overview.png',optimize=True)
    print(f'Wrote {HERE / "silhouette-geometry.json"} and silhouette-overview.png')

if __name__=='__main__': main()
