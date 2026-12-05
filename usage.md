# Examples

## Basic Search
To do a basic search you'll need to set the following parameters:

### Required
- **Booru**: The booru you want to search on.
- **Tags to search (pre)**: The tags to search for on the booru. These should be the same used on a booru, but separated by a comma (e.g. `'1girl, solo'`).

### Optional
- **Max Pages**: Normally Ranbooru draws random posts from the whole search and this setting does not apply. It is the number of 100-post pages to pick from when your tags set their own order (such as `sort:score`), when the booru refuses a random draw, or on Danbooru when both tag slots are used.
- **Tags to remove (post)**: These are the tags to remove from the prompt after the search. (e.g. If you search for `'1girl, solo'` and remove `'solo'`, the final prompt won't have 'solo' in it.)
- **Use the same prompt for all images**: By default you'll get a different prompt for each image you create. If you want to use the same prompt for all images, set this to true.

## Post ID
You can search for a specific post ID by setting the following parameters:

### Required
- **Booru**: The booru you want to search on. Every booru supports this.
- **Post ID**: The ID of the post you want to search for. This is the number at the end of the URL of the post. (e.g. `https://danbooru.donmai.us/posts/123456` --> `123456`)

### Optional
- **Tags to remove (post)**: These are the tags to remove from the prompt after the search. (e.g. If you search for `'1girl, solo'` and remove `'solo'`, the final prompt won't have `'solo'` in it.)

## Img2Img
You can use the prompt plus the original image of the random booru pictures to create an img2img image. To do this, set the following parameters:

### Required
- **Booru**: The booru you want to search on.
- **Tags to search (pre)**: The tags to search for on the booru. These should be the same used on a booru, but separated by a comma (e.g. `'1girl, solo'`).
- **Use img2img**: Set this to true to use the img2img mode.

### Optional
- **Max Pages**: Normally Ranbooru draws random posts from the whole search and this setting does not apply. It is the number of 100-post pages to pick from when your tags set their own order (such as `sort:score`), when the booru refuses a random draw, or on Danbooru when both tag slots are used.
- **Tags to remove (post)**: These are the tags to remove from the prompt after the search. (e.g. If you search for `'1girl, solo'` and remove `'solo'`, the final prompt won't have 'solo' in it.)
- **Use the same prompt for all images**: By default you'll get a different prompt for each image you create. If you want to use the same prompt for all images, set this to true.
- **Denoising Strength**: This is the strength of the img2img denoiser. The higher the number, the more the picture will differ from the original. The default is 0.75.
- **Use last image as img2img**: By default you'll get a different image for each image you create. If you want to use the same image for all images, set this to true.

## Additional Modes
These can be used with the Basic Search and img2img examples.
### Prose mode
Enable `Prose mode` when your prompt is tags followed by prose. Ranbooru puts the fetched tags after your tags and before the prose, and leaves the prose exactly as you typed it, line breaks and commas included. Limit tags, Max tags, Skip tags already in prompt, Change Background and Change Color work on the tags only.

```
masterpiece, 1girl, A girl, soaked by the rain, waits at the bus stop.
→ masterpiece, 1girl, <fetched tags>, A girl, soaked by the rain, waits at the bus stop.
```

The prose starts at the first part (between commas) that reads as a sentence: it has `.`, `!` or `?` outside brackets, or six words or more. If that part starts in lowercase, the prose moves back to an earlier part on the same line that starts with a capital letter (`A girl, smiling softly, stands…`), so a sentence with commas stays whole; it doesn't move back past a tag (one word, or one with `_`). Brackets without a partner, such as `>_<` or `<3`, are plain text, and keywords such as `BREAK` don't count as capitals. To be sure where the prose starts, put it on its own line: after a line break, a lowercase sentence with no capital before it takes its whole line. Without one, a capitalised name right before a lowercase sentence (`Hatsune Miku, she sings.`) is taken as the start of the prose, and so is a title written with spaces that ends in `!` or `?` (`love live!`; `love_live!` and `k-on!` are fine). A prompt with no sentence is all tags, and Prose mode changes nothing. Prompts that start with prose are not supported: the fetched tags always go before it.

### Only Poses
Enable `Only poses` to keep the composition of the random posts (pose, action, expression, camera angle, subject count like `1girl`) while removing the tags that describe *who* is in the picture:
- **Appearance:** hair colour, length and style (`long_hair`, `twintails`, `blunt_bangs`), eyes (`blue_eyes`, `slit_pupils`), skin, body type (`large_breasts`, `muscular`), animal ears, tails, horns, wings and halos, moles, scars and freckles.
- **Character, copyright and artist names:** removed using the booru's own tag categories on **Danbooru and AIBooru**. On **e621**, whose posts no longer include categories, the prompt's tags are looked up with e621's tag API (usually one request per generation, cached), and artist, copyright, character and species tags are removed. This lookup also runs without Only poses: like the old adapter, e621 meta, lore and invalid tags (`hi_res`, `2026`, `16:9`) are always left out of the prompt. If the lookup fails, generation continues without it. On **Gelbooru**, which uses the same tag names but doesn't report categories, a list of Danbooru's most-used names is used instead (`pose_name_tags.json`: 20,000 characters, 5,000 copyrights, ~9,700 artists). Measured on recent Danbooru posts, this list covers about 97% of copyright tags, 83% of character tags and only about 23% of artist tags, because there are so many artists. Expect most artist names to get through. Tags shaped like `name_(series)` are also removed when the series is a known Danbooru copyright or a common series abbreviation such as `kancolle` or `fate`. Costume qualifiers like `_(1st_costume)` or `_(swimsuit)` don't count. This rule catches about half of the characters the list misses, along with series-specific items such as `vision_(genshin_impact)`. Other boorus only catch `*_(artist)` and `*_(cosplay)` tags unless the experimental option below is on.
- **Experimental: strip Danbooru name list on every booru:** applies the same name list on every other booru (checked on Safebooru, Xbooru and Konachan). A name that doesn't exist on that booru simply matches nothing. Very short artist names are left out of the list because they are often ordinary words elsewhere.

`Strip clothing & accessories` is a separate toggle (off by default). It works with or without `Only poses` and removes outfits, legwear, footwear, headwear, hair ornaments, jewelry, glasses and makeup (`white_shirt`, `pleated_skirt`, `school_uniform`, `hair_ribbon`).

`Replace stripped clothing with my own` appears under `Strip clothing & accessories` when that is on. Tick it and type your own clothing tags in **My clothing tags** (commas or new lines, e.g. `hoodie, denim_shorts, sneakers, baseball_cap`). Each kind of garment the post loses is swapped for one of your tags of the same kind, where the stripped tag was:

| Kind | Examples |
| --- | --- |
| top | `shirt`, `hoodie`, `jacket`, `sweater`, `bra`, `topwear` |
| bottom | `skirt`, `shorts`, `jeans`, `pants`, `panties`, `bottomwear` |
| full body | `dress`, `school_uniform`, `swimsuit`, `bodysuit`, `kimono` |
| legwear | `thighhighs`, `pantyhose`, `socks` |
| footwear | `shoes`, `boots`, `sneakers`, `high_heels` |
| headwear | `hat`, `cap`, `hood`, `hair_ribbon`, `headband` |
| handwear | `gloves`, `mittens`, `wristband` |
| accessory | everything else: jewelry, glasses, neckwear, makeup |

The kind comes from the tag's last words, so `white_shirt` and `(red hoodie:1.2)` are both tops. A post with `white_shirt, collared_shirt` gets one top, not two; if you list several tops, one is picked at random for each image (with `Same prompt`, every image of the run gets the same pick). The outfit is either one full-body garment or a top and/or bottom, never both: a stripped dress gets one of your dresses if you listed one, otherwise a top and a bottom; a stripped top or skirt gets the same kind, otherwise a dress. If none of your tags fits a stripped top, bottom or dress, one of your tags is picked at random instead, so the figure isn't left undressed by accident. Accessories are only replaced by your own accessories. Only what was stripped is replaced: a `nude` or `topless` post stays that way. `Limit tags` and `Max tags` cut from the end of the prompt afterwards, so they can drop a replacement too. Your tags are added as you typed them (only `Convert "_" to spaces` still applies), are never stripped again, and are left out when the prompt already has them.

Tags from Danbooru's posture, gestures, hands, sexual positions, face (expressions), image composition, focus and character count [tag groups](https://danbooru.donmai.us/wiki_pages/tag_groups) are never removed, so `closed_eyes`, `looking_back`, `hand_in_own_hair` and `skirt_lift` stay.

The lists use Danbooru's tag names, which Gelbooru, Safebooru and most other boorus share; e621 uses its own vocabulary, so e621 posts also get e621-specific lists built from e621's own [tag groups](https://e621.net/wiki_pages/tag_groups) (anatomy, weight, markings; pose, facial expressions and touching are never removed). These cover tufts, markings, pawpads, countershading, tail and ear shapes and body weight. Body-plan tags such as `anthro`, `feral` and `biped` are kept. With **Strip clothing & accessories**, e621 posts also lose e621's garment vocabulary (`topwear`, `bottomwear`, `legwear`, `black_bottomwear`, `denim_bottomwear`, piercings, uniforms, costumes), from its clothes, outfits and piercing tag groups. As on Danbooru, tags saying whether someone is dressed (`clothing`, `clothed`, `nude`, `topless`, `underwear_only`) and clothing actions or states (`shirt_lift`, `open_clothing`, `torn_topwear`, `wet_clothing`) are kept. Anything that gets through can be removed with **Tags to remove (post)**.

The lists live in `pose_tag_groups.json` and `pose_name_tags.json`. To refresh them from Danbooru, run `python tools/build_pose_tag_groups.py` (or add `groups` / `names` to rebuild one file).
