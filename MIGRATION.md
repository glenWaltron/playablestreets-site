# Migration notes (Squarespace to static site)

Copied from the live Squarespace site on 15 December 2026. Copy is verbatim. Layouts are simplified.

## Structure

- Squarespace gave every page the same browser title, so each page now uses its own name, for example "Reflection | Playable Streets".

- Each page lives at `<url path>/index.html`, so old URLs keep working (for example `/reflection/index.html` serves `/reflection`).
- `css/style.css` is the only stylesheet. Fonts (Barlow Condensed, Poppins) load from Google Fonts.
- `images/<page>/` holds web sized images (max 1600px wide). Print originals belong in the external press folder, not here.
- `files/` holds downloadable documents.
- `_redirects` maps old Squarespace URLs (tags, categories, folders) for Cloudflare Pages.
- The header nav and footer are repeated in every page. Change them with a find and replace across all `index.html` files.
- `tools/` has the import scripts used for this copy. Re-run them before cutover if Squarespace pages change.

## Still to do before going live

1. **Squarespace hosted videos** (listed below) need uploading to Cloudflare Stream. Each shows as a dark "Video" box with `data-squarespace-hls` holding the current source. These stop working when Squarespace is cancelled, so download them first (or use your original files).
2. **Forms**: the Contact form and the newsletter signup (Contact page and home page) were Squarespace blocks and are removed. The contact page still shows hello@playablestreets.com. Options: a free form service, or a Cloudflare Pages Function.
3. **Two large GIFs** (about 20 MB each) on the home page and Skylines & Storylines would load faster as short Stream videos.
4. **Broken links already on the live site**: /duet-arts (home page), /the-plants, /contact-donate, /playspace-abbotsford-convent, /in-touch-art-space-1, /sounds-exquisite, /s/GreenBookBlog.
5. **Image consent**: check photography is cleared before adding any download links.
6. DNS and domain stay on Squarespace until Glen gives the go ahead.

## Pages not in the main menu

These are live on Squarespace but not in the menu. They were copied so links keep working. Delete any you no longer want.


- `/associated-artists-1` Associated Artists
- `/cgdsignalboxes` CGDSignalBoxes
- `/clocksgallery` CLOCKS Gallery
- `/coldvoiceedu` ColdVoiceEdu
- `/deep-sea-creatures` Deep Sea Creatures
- `/design-a-kidstrument` Design a Kidstrument
- `/dream-big-noarlunga-downs` DREAM BIG NOARLUNGA DOWNS
- `/gallerycgdsignalboxes` GALLERY_CGDSignalBoxes
- `/in-touch` In Touch
- `/interactive-live-music` Interactive Live Music
- `/jamesstreetparklet` James Street Parklet
- `/jgtime` Jim&amp;GlenTimeline
- `/kite-choir-presenters` Kite Choir For Presenters
- `/musical-chairs-gallery` MUSICAL CHAIRS GALLERY
- `/playable-streets-gallery` PLAYABLE STREETS GALLERY
- `/playablepages` Playable Pages
- `/ps-channel-1` PS CHANNEL
- `/ps-channel-1/blog-post-title-three-sn6bc` Interview With Cayn Borthwick
- `/ps-gallery` PS Gallery
- `/reflect-on-this-workshops` Reflect On This Workshops
- `/research` RESEARCH
- `/skylines` Skylines and Storylines sign up
- `/skylinesandstorylines` Skylines &amp; Storylines
- `/the-musical-plants-gallery` THE MUSICAL PLANTS GALLERY
- `/the-musical-plants-gallery-1` THE MUSICAL PLANTS GALLERY (Copy)
- `/touchable-sound-evaluation` TOUCHABLE SOUND EVALUATION
- `/whats-on` WHAT&#x27;S ON?
- `/workshops` Workshops

## Videos

### Squarespace hosted (move to Cloudflare Stream)

- `/burrow` (169s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/c0cc4999-3361-4475-b27f-93f46422984e/playlist.m3u8
- `/cgdsignalboxes` (157s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/990bd62e-86d3-4b7f-871b-16aa5d6bb63d/playlist.m3u8
- `/clippy` (554s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/a5a9b060-fbac-4de2-9cef-04e431756d79/playlist.m3u8
- `/coldvoice` (26s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/ac105b26-f4f4-403c-816a-a0bba258c6dc/playlist.m3u8
- `/faces-and-places` (320s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/119b7078-6479-4612-ac9a-c1c1274c0d6a/playlist.m3u8
- `/hugme` (13s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/8b2c04c0-800a-49ab-98fc-26d0bb9e6c61/playlist.m3u8
- `/` background: https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/e3b088f6-1a8d-474f-8b47-7139716c4183/playlist.m3u8
- `/islands` (21s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/41a8611f-4cf3-4af0-bca2-8155ae8c7fe7/playlist.m3u8
- `/kidstruments` (54s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/d6187774-48f0-473c-8291-a5213c3e7baa/playlist.m3u8
- `/kite-choir-presenters` background: https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/9abdae22-cbcd-44c7-8788-3f768b419771/playlist.m3u8
- `/musical-chairs-by-io` (36s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/29270ec6-89f7-4d06-b466-8a86b4a9054c/playlist.m3u8
- `/reach-out-sounds` (27s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/9045a4ed-a2b8-4864-807e-5908e60cb899/playlist.m3u8
- `/reflection` (60s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/bd42a317-b0d3-44a5-a2df-9d386b94ad7b/playlist.m3u8
- `/reflection` (98s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/21b60950-9d35-4328-9963-74804cafccd2/playlist.m3u8
- `/sounding-stories` (44s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/151f0f2f-3403-46dd-bab8-2f7d09c7c68d/playlist.m3u8
- `/soundtouch` (139s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/bfbac25f-a421-4c88-8d2c-bbde5279046f/playlist.m3u8
- `/soundtouch` (37s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/939079c3-c47f-40db-86db-424fa5647742/playlist.m3u8
- `/the-musical-plants` (33s): https://video.squarespace-cdn.com/content/v1/5e37f1409aaeb03ee789ecc7/1760151913125-KN7V2HJJB8R97DPWY9O0/playlist.m3u8

### YouTube and Vimeo embeds (left as embeds)

- `/blog/2-weeks-in-cowwarr-86ey7`: https://www.youtube.com/embed/cLgnGDjvxvg
- `/blog/2-weeks-in-cowwarr-86ey7`: https://www.youtube.com/embed/OdHJIh7ycT4
- `/blog/2-weeks-in-cowwarr-86ey7`: https://www.youtube.com/embed/yd9rKougmdg
- `/blog/2017/5/29/playspace-video-by-lily-youngsmith-xabgm-7ejsm`: https://www.youtube.com/embed/7QwjURBSIPA
- `/blog/2017/5/29/playspace-video-by-lily-youngsmith-xabgm-7ejsm`: //www.youtube.com/embed/OihbIgXBsMU?wmode=opaque&enablejsapi=1
- `/blog/2017/5/29/playspace-video-by-lily-youngsmith-yj7wr`: https://www.youtube.com/embed/95rLri0YjQI
- `/blog/2017/5/29/playspace-video-by-lily-youngsmith-yj7wr`: https://www.youtube.com/embed/f3092ieGrnk
- `/blog/2018/9/28/a-newbie-guide-to-ars-electronica-festival-lzxsg`: //www.youtube.com/embed/tDJE20tTJMo?wmode=opaque&enablejsapi=1
- `/blog/2019/10/15/the-expanding-universe-by-laurie-spiegel-84cmj`: //www.youtube.com/embed/dYUZmsfm4Ww?wmode=opaque&enablejsapi=1
- `/blog/2019/10/1/daphne-oram-electronic-music-pioner-897lg`: //www.youtube.com/embed/fZsTrB4-m2M?wmode=opaque&enablejsapi=1
- `/blog/2019/11/15/closer-touch-and-skin-interfaces-nhkjf`: https://player.vimeo.com/video/37367946?app_id=122963&wmode=opaque
- `/blog/2019/11/15/closer-touch-and-skin-interfaces-nhkjf`: https://player.vimeo.com/video/185784295?app_id=122963&wmode=opaque
- `/blog/2019/11/1/ada-lovelace-the-first-computer-programmer-62pdw`: //www.youtube.com/embed/QgUVrzkQgds?wmode=opaque&enablejsapi=1
- `/blog/2019/12/1/delia-derbyshire-the-doctor-who-theme-fljlr`: //www.youtube.com/embed/CM8uBGANASc?wmode=opaque&enablejsapi=1
- `/blog/2019/5/15/pataphysics-your-favorite-cult-artists-favorite-pseudoscience-axl3n`: //www.youtube.com/embed/8Co0_BZiLdg?wmode=opaque&enablejsapi=1
- `/blog/2019/5/7/suzanne-ciani-americas-first-female-synth-hero-6yzsf`: //www.youtube.com/embed/QRx-YdqHLus?wmode=opaque&enablejsapi=1
- `/blog/2019/5/7/suzanne-ciani-americas-first-female-synth-hero-6yzsf`: //www.youtube.com/embed/fZscRHkLMt0?wmode=opaque&enablejsapi=1
- `/blog/2019/6/15/the-science-of-touch-xbaak`: //www.youtube.com/embed/lW8pJ7E9taQ?wmode=opaque&enablejsapi=1
- `/blog/2019/6/1/skin-based-interface-from-mit-researchers-xmyk2`: //www.youtube.com/embed/GVt7v4rQ2JI?wmode=opaque&enablejsapi=1
- `/blog/2019/7/15/making-music-with-plants-t6cga`: //www.youtube.com/embed/6GjyUTMVTIw?wmode=opaque&enablejsapi=1
- `/blog/2019/7/15/making-music-with-plants-t6cga`: //www.youtube.com/embed/RQ_bArSd-iE?wmode=opaque&enablejsapi=1
- `/blog/2019/7/15/making-music-with-plants-t6cga`: https://player.vimeo.com/video/369821678?app_id=122963&wmode=opaque
- `/blog/2019/7/15/making-music-with-plants-t6cga`: //www.youtube.com/embed/wYU18eiiFt4?wmode=opaque&enablejsapi=1
- `/blog/2019/7/1/haptography-digitizing-our-sense-of-touch-tj3n8`: //www.youtube.com/embed/6wJ9Aakddng?wmode=opaque&enablejsapi=1
- `/blog/2019/8/1/project-soli-skin-based-interface-research-7dzz8`: //www.youtube.com/embed/0QNiZfSsPc0?wmode=opaque&enablejsapi=1
- `/blog/2019/9/15/maywa-denkis-nonsense-machines-ayl3b`: //www.youtube.com/embed/vX-dEq4UDYI?wmode=opaque&enablejsapi=1
- `/blog/bells-koala-drummer-welsh-juggler-xh633`: https://www.youtube.com/embed/Sw3GIR70HAY
- `/blog/envelop-audio-workshop`: //www.youtube.com/embed/dTcM18KWoUg?wmode=opaque&enablejsapi=1
- `/blog/goin-up-country-1-clmwh`: https://www.youtube.com/embed/PD7A_wYnyck
- `/blog/goin-up-country-1-clmwh`: https://www.youtube.com/embed/RusmM57kAJ4
- `/blog/helloworld-cnsk3`: https://www.youtube.com/embed/3ib2Srsouss
- `/blog/helloworld-cnsk3`: https://www.youtube.com/embed/-phwGzFLdGM
- `/blog/helloworld-cnsk3`: https://www.youtube.com/embed/N2eBHvwhgQc
- `/blog/playtronica-touch-interfaces-and-performance`: //www.youtube.com/embed/468Swh4cRug?wmode=opaque&enablejsapi=1
- `/blog/playtronica-touch-interfaces-and-performance`: //www.youtube.com/embed/Exx8iZUfqmE?wmode=opaque&enablejsapi=1
- `/blog/radiohead-800-x-slower`: //www.youtube.com/embed/XiKWfcy-Z70?wmode=opaque&enablejsapi=1
- `/blog/radiohead-800-x-slower`: //www.youtube.com/embed/2Agt3XfmccM?wmode=opaque&enablejsapi=1
- `/blog/sound-and-cardboard`: https://player.vimeo.com/video/170584129?app_id=122963&wmode=opaque
- `/blog/sound-and-cardboard`: https://player.vimeo.com/video/97347144?app_id=122963&wmode=opaque
- `/blog/sound-and-cardboard`: https://player.vimeo.com/video/7235817?app_id=122963&wmode=opaque
- `/collab-o-mations`: https://www.youtube.com/embed/2q3B3IDWZzE?feature=oembed
- `/endling`: https://player.vimeo.com/video/962775532?badge=0&autopause=0&player_id=0&app_id=58479
- `/in-touch`: https://www.youtube.com/embed/xdaPrLgtLgQ?rel=0&showinfo=0
- `/in-touch`: //www.youtube.com/embed/jV-kEsDChsM?wmode=opaque&enablejsapi=1
- `/kite-choir-presenters`: https://player.vimeo.com/video/1158710984?app_id=122963
- `/musical-chairs-by-io`: https://www.youtube.com/embed/VJ8-LtN9TJc?start=15&feature=oembed
- `/playablepages`: //www.youtube.com/embed/Yz0R146mN2E?wmode=opaque&enablejsapi=1
- `/playablepages`: //www.youtube.com/embed/FM-aqxlM69o?wmode=opaque&enablejsapi=1
- `/ps-channel-1/blog-post-title-three-sn6bc`: https://www.youtube.com/embed/sdUAoKvVQzI?feature=oembed
- `/skylinesandstorylines`: //www.youtube.com/embed/FM-aqxlM69o?wmode=opaque&enablejsapi=1
- `/sounding-stories`: //www.youtube.com/embed/DsVn3vAlMzc?wmode=opaque&enablejsapi=1
- `/the-musical-plants`: https://www.youtube.com/embed/XfioBW4z4Uo?feature=oembed
- `/the-musical-plants`: https://www.youtube.com/embed/KnhqObVV44c?feature=oembed
- `/training-internships`: https://www.youtube.com/embed/qANnt07gF7Y?feature=oembed
