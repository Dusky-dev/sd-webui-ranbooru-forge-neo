/* Ranbooru setting descriptions, shown as hover tooltips on each setting's
 * title, the way Forge Neo's own hints.js does for its controls, instead of
 * as text under every setting.  Titles are Gradio's label spans:
 * span[data-testid="block-info"] for sliders, textboxes, radios and
 * dropdowns, and the span inside a checkbox's <label>.
 *
 * Keys must match the labels in scripts/ranbooru.py exactly
 * (tests/test_ranbooru_hints.py checks this).
 */
(function () {
    "use strict";

    const RANBOORU_HINTS = {
        "Booru": "Site the random posts come from",
        "Post ID": "Use this exact post instead of a random one",
        "Tags to Search (Pre)": "Comma-separated tags added to the booru search, e.g. 1girl, solo",
        "Tags to Remove (Post)": "Comma-separated tags left out of the fetched tags; *hair removes every tag containing \"hair\"",
        "Mature Rating": "Rating of the posts to search for",
        "Remove bad tags": "Leave out tags you rarely want, such as watermarks, text and censoring",
        "Shuffle tags": "Put the fetched tags in random order",
        "Only poses (strip appearance, character, copyright & artist tags)":
            "Names come from booru tag categories on Danbooru/AIBooru and from Danbooru's top-name list on Gelbooru",
        "Strip clothing & accessories": "Leave out outfits, legwear, shoes, headwear, jewelry, glasses and makeup (works with or without Only poses)",
        "Replace stripped clothing with my own":
            "Each stripped top, bottom, dress, legwear, shoes, headwear, gloves or accessory is swapped for one of your tags of the same kind; if none fits a stripped top/bottom/dress, a random one of your tags is used",
        "My clothing tags": "Comma-separated clothing tags to put in place of the stripped ones",
        "Experimental: strip Danbooru name list on every booru":
            "With Only poses, also removes Danbooru's ~35k most-used character, copyright and artist names on boorus other than Gelbooru",
        "Skip tags already in prompt":
            "Leave out fetched tags you already typed, e.g. blue_hair when the prompt has (blue hair:1.2)",
        "Convert \"_\" to spaces": "Write fetched tags with spaces, e.g. blue hair instead of blue_hair",
        "Use same prompt for all images": "Use one prompt for every image of the run, instead of a different post for each image",
        "Prose mode":
            "Put the fetched tags after your tags and before your prose, and leave the prose as typed (Limit/Max tags count only the tags). The prose starts at the first sentence; start it on a new line to be sure",
        "Limit tags": "Keep this share of the tags, dropping from the end",
        "Max tags": "Keep at most this many tags, dropping from the end",
        "Max Pages":
            "Posts are normally drawn at random from the whole search; pages are used only when the tags set their own order (sort:/order:) or a random draw isn't possible",
        "Change Background": "Add or remove background tags",
        "Change Color": "Make the result colored, limited palette or monochrome by adding or removing tags",
        "Sorting Order": "Make high- or low-score posts more likely among the fetched posts",
        "Use img2img": "Also use the booru picture: each image is an img2img pass on its post's picture",
        "Send to Controlnet": "With Use img2img: send the first booru picture to ControlNet Unit 1 instead of running img2img; Denoising sets the unit's weight",
        "Denoising": "img2img denoising strength (higher changes the picture more), or the ControlNet weight with Send to Controlnet",
        "Use last image as img2img": "Use the same booru picture for every image of the run",
        "Crop Center": "Crop the booru picture at its center to your width and height",
        "Use cache": "Reuse booru API replies for an hour (faster, but repeats the same pages)",
    };

    const TITLE_SELECTOR = 'span[data-testid="block-info"], label > span';

    function ranbooruPanels() {
        const root = typeof gradioApp === "function" ? gradioApp() : document;
        // InputAccordion: the panel's id is the script elem_id; its hidden
        // checkbox has the same id plus "-checkbox".
        return root.querySelectorAll('[id$="_ra_enable"]:not([id$="-checkbox"])');
    }

    function applyHints() {
        for (const panel of ranbooruPanels()) {
            for (const span of panel.querySelectorAll(TITLE_SELECTOR)) {
                const hint = RANBOORU_HINTS[(span.textContent || "").trim()];
                if (!hint || span.title === hint) continue;
                span.title = hint;
                span.classList.add("ranbooru-hint");
                // A checkbox's box shows the hint as well.
                const label = span.closest("label");
                const input = label && label.querySelector("input");
                if (input) input.title = hint;
            }
        }
    }

    let timer = null;
    function scheduleHints() {
        clearTimeout(timer);
        timer = setTimeout(applyHints, 250);
    }

    if (typeof onUiUpdate === "function") {
        // Visibility toggles and the browser-load restore remount nodes.
        onUiUpdate(scheduleHints);
    }
    if (typeof onUiLoaded === "function") {
        onUiLoaded(applyHints);
    }
})();
