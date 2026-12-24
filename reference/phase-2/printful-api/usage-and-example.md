# Printful mockup examples and asset terms

## What the public examples show

The faiz-gh generator targets Printful product **257**, an all-over-print men's crew-neck T-shirt. It hardcodes variant 8852 (White/M), scales the artwork to a wide composite, crops the torso, mirrors it for the back and swaps the sleeve crops. The remote request supplies one image per placement. The example shows how to split and submit artwork. Its crop and sleeve choices belong to that T-shirt. The author distributes the code under GPL-3.0. This experiment used original scripts and artwork. [Pinned generator source](https://github.com/faiz-gh/printful-api-mockup-generator/blob/4e932f33e65c85fb839576c9683b922aa7c4e7d5/main.py#L26-L83) · [Repository license](https://github.com/faiz-gh/printful-api-mockup-generator/blob/4e932f33e65c85fb839576c9683b922aa7c4e7d5/LICENSE)

Printful’s PHP SDK test also uses product 257. It specifies six sizes and four image URLs for the default, back, left sleeve and right sleeve placements. For one variant it asserts one main view and three extra views. The assertions check the count of generated views. They supply no measurement of sleeve orientation or seam continuity. [Pinned SDK test, lines 229–254](https://github.com/printful/php-api-sdk/blob/117fff7ef6efec7ec1330b50004be70d759bb924/tests/MockupGenerator/MockupGenerationTest.php#L229-L254)

**Product identity matters.** Fourthwall's Sublicolor 141 sweatshirt (`pro_320`) maps to Printful catalog product 320; Sublicolor 140 hoodie maps to product 388. They are not Printful API products 141 and 140. Product 257 is a different garment and is not a suitable sweatshirt mockup reference, even though all are Printful catalog products. See the [Printful catalog record for 320](https://api.printful.com/products/320), [388](https://api.printful.com/products/388), and [257](https://api.printful.com/products/257).

## Application to the observed Fourthwall product

Fourthwall designer entries #141 and #140 opened Printful's embedded designer in the observed workflow. For these specific products, the official Printful product records and native designer M-size regions agreed with the measured panel setup recorded in this Phase 2 evidence. This supports using the Printful panel model for the observed Sublicolor sweatshirt/hoodie workflow. It does not prove that every Fourthwall listing uses Printful or guarantee which supplier will fulfill a future order; verify the actual product route and preview again before publishing.

The API's v1 mockup input requires `files[].image_url`, including when a `position` object is supplied. Position adjusts placement within a printable area; it does not replace the image URL, and width/height values alone are not an image input. See [Printful API documentation](https://developers.printful.com/docs/). Mockup generation is asynchronous: create a task and poll its status, respecting the documented wait guidance. Treat returned preview URLs as temporary and download only assets your use is permitted to retain.

## Usage terms and practical boundary

Printful's [Terms of Service, §4.6](https://www.printful.com/policies/download/terms-of-service) limit digital items and results created through its products/services to advertising, promoting, offering, and selling Printful products; they may not be used for unrelated products from other manufacturers or other purposes such as stock-image resale. Read this as a product-specific restriction. It does not establish a blanket prohibition on selling an actual Printful-made product through Fourthwall as a channel. The evidence here also does not establish an exclusive future fulfillment route. If a later publication uses a different supplier or product, confirm that specific route and applicable asset permissions first.

Public sources established the examples and asset terms. The separate [authenticated experiment](README.md#authenticated-results) retrieved actual template positions and mockup styles. It incurred no cost. Remote mockup pricing and turnaround were outside the measurements.

For a future remote comparison, the documented request would use the matched product, its M variant and one accessible artwork image per placement. The visual test would compare the stripe centers in a returned view with the two native captures. Physical tolerances require examining sewn garments.
