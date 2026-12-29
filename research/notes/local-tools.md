# Local voices, local video, and the HP

Raw notes, gathered 28 Dec 2026. Quotes come from the linked pages. If these disagree with the [docs](../../docs/), the docs are newer.

## Free voices

Here's what the search turned up. It didn't cover CPU speed or long-narration performance, so those need testing on your own hardware.

- **Kokoro-82M (English and Hindi, fixed voices):** A Cekura review, which read the license files and model cards for 16 open-weight models, calls Kokoro-82M a small, Apache-licensed English voice that's ready to ship. Another guide says available voices include American and British English, Spanish, French, Hindi, Italian, Japanese, Brazilian Portuguese, and Mandarin Chinese. The standard model does not clone a speaker from a sample recording or design a voice from a text prompt. One vendor blog says it generates studio-quality speech nearly 100x faster than real-time on a GPU. That is a vendor claim with no CPU figure.

- **Chatterbox (multilingual, voice cloning, MIT):** Cekura describes it as MIT-licensed voice cloning in 23 languages. It includes Turbo (350M), Nano (110M), and Multilingual V3 (500M) models. Cekura also notes the GitHub README carries a notice that the project is retired research as of August 2026 and remains public under the MIT license. Check that status before you build on it.

- **Other options:** One guide lists CosyVoice2 — Best Multilingual (Apache 2.0) and says it is larger than Kokoro but produces uniquely expressive conversational audio. Cekura says XTTS-v2 is for non-commercial projects that already depend on Coqui.

- **Caveats:** Most of these sources are vendor blogs, including TTS.ai and Cekura, which sell voice services, so treat their rankings with caution. Neither source gives CPU benchmarks or long-form stability results. For long narration, benchmark each candidate on your own CPU, check the license file directly, and confirm Hindi quality with native-speaker listening tests.

Pages found:

- [New: Cekura Voice AI BenchmarksView results](https://www.cekura.ai/blogs/open-source-tts)
- [7 Best Open-Source Text-to-Speech Models in 2026](https://www.scriptbyai.com/best-open-source-tts-models/)
- [The Complete Guide to Open Source Text-to-Speech in 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=hi)
- [The Complete Guide to Open Source Text-to-Speech in 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=te)
- [The Complete Guide to Open Source Text-to-Speech in 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=mr)
- [The Complete Guide to Open Source Text-to-Speech in 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=gu)
- [The Complete Guide to Open Source Text-to-Speech in 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=pa)
- [The Complete Guide to Open Source Text-to-Speech in 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=kn)
- [The Complete Guide to Open Source Text-to-Speech in 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=ne)
- [The Complete Guide to Open Source Text-to-Speech in 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=sd)
- [open source text to speech guide 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=rw)
- [The Complete Guide to Open Source Text-to-Speech in 2026](https://tts.ai/blog/open-source-text-to-speech-guide-2026/?lang=mi)

## AI video on a laptop

I found no benchmark for an RTX 3070 laptop specifically. The closest data points are 8GB laptop and desktop reports, and they are mostly anecdotal.

**LTX-2 (19B):** Quantized builds are the route to 8GB. One guide says GGUF quantized versions enable generation on mainstream consumer GPUs like the RTX 4060, RTX 4070, and even older cards with limited memory. A Reddit-sourced report describes an 8GB VRAM 4060 (Mobile) Laptop, 64 GB RAM setup, generating 10 sec videos at 768 X 768 within 3 mins. Another user reports that LTX is very vram friendly but it's hungry with RAM, at least 32GB RAM you need to make it run smoothly. System RAM matters as much as VRAM here.

**Image-to-video quality caveat:** One source notes that image-to-video generation for the LTX-2 models still needs refinement. You might encounter static or frozen video outputs when using non-photorealistic images.

**Wan 2.2 5B:** Its official model card says the TI2V-5B supports 720P video generation at 24 FPS. A quantized FP8 version is available, and it is described as running on consumer-grade graphics cards like 4090. I found no verified 8GB results for it. One blog says Wan 2.2 will not run on 8GB, but that is a low-reliability source.

**Speed:** Timings vary widely with settings and hardware. A blog reports 5-second 768x512 video in 45-90 seconds on an RTX 4090, which is not comparable to 8GB laptop hardware. Lightricks' own guide notes that a longer 8-second video, the generation time will increase to three minutes because it will require more than 32GB of VRAM and automatically engage weight streaming.

**Bottom line:** On an 8GB laptop GPU, LTX-2 with a GGUF quant and offloading is the more practical option, with reported times of a few minutes for ~10-second clips at lower resolutions. Wan 2.2 5B is less well documented at 8GB. For a 3070 laptop specifically, expect results similar to the 8GB 4060 Mobile report, but verify with your own tests.

Pages found:

- [LTX-2: Efficient Joint Audio-Visual Foundation Model](https://arxiv.org/pdf/2601.03233)
- [Quick Start Guide For LTX-2 In ComfyUI](https://www.nvidia.com/en-sg/geforce/news/rtx-ai-video-generation-guide/)
- [DEV Community](https://dev.to/gary_yan_86eb77d35e0070f5/how-to-install-and-configure-ltx-2-gguf-models-in-comfyui-complete-2026-guide-1d3m)
- [video generation 148010191](https://www.patreon.com/TheLocalLab/posts/video-generation-148010191)
- [AI Video Generation Speed Benchmarks 2025: LTX-2 vs Wan vs Kling Tested](https://apatero.com/blog/ai-video-generation-speed-benchmarks-2025)
- [LTX Video 2](https://nathanshipley.github.io/banodoco-kb/kb/ltx2/index.html)
- [Wan2.2 TI2V 5B FP8](https://huggingface.co/unsloth/Wan2.2-TI2V-5B-FP8)
- [optimization quantized](https://huggingface.co/spaces/marrtrobinson/wan_more_images/blob/main/optimization_quantized.py)
- [t.me](https://t.me/s/rStableDiffusion/59648)
- [huggingface.co](https://huggingface.co/Kijai/LTXV2_comfy/discussions/32)

## The HP 14-ep2xxx

The search didn't turn up HP's official spec sheet for the 14-ep2xxx line. The closest match is Notebookcheck's page for the 14-ep2000, which lists the core specs:

- **Processor:** Intel Alder Lake-N Processor N150. Notebookcheck's other entry describes it as an entry-level mobile processor (SoC) of the Twin Lake family.
- **Graphics:** Integrated Intel UHD Graphics 24EUs (Alder Lake-N).
- **Display and weight:** 14.00 inch, 16:9, 1366 x 768 pixels, at about 1.45 kg.
- **RAM:** I found no RAM figure for the 14-ep2000 itself. Retail listings for the closely related 14-ep1047nr and the N150 HP Stream 14 show 8GB and 4GB configurations, respectively, so the 14-ep2xxx RAM likely varies by configuration.

Other 14-ep models in the results use different chips. The 14-ep0096nia has an Intel Core i3-N305 with integrated UHD Graphics and 8 GB of RAM, and the 14-ep0119TU has an Intel Core i7-1355U with Iris Xe Graphics and 16 GB of RAM. Those are not 14-ep2xxx units, so check the exact model number on the box or the HP support page before relying on them.

Pages found:

- [HP Laptop 14-ep0001nx (8F1M6EA)](https://hp.com/sa-en/products/laptops/product-details/product-specifications/2101845076)
- [Notebookcheck Logo](https://www.notebookcheck.net/HP-14-ep2000.1185994.0.html)
- [HP Laptop 14-ep0029ne (A57DMEA)](https://hp.com/emea_middle_east-en/products/laptops/product-details/product-specifications/2102420743)
- [HP Laptop 14-ep0024TU (80R06PA)](https://hp.com/bd-en/products/laptops/product-details/product-specifications/2101704038)
- [Presidents’ Day Sale](https://hp.com/us-en/shop/pdp/hp-laptop-14t-ep100-14-a00x9av-1)
- [HP Laptop 14-ep0032nia (94Z40EA)](https://hp.com/emea_africa-en/products/laptops/product-details/product-specifications/2102014570)
- [HP Laptop 14-ep0009ni (B16Q0EA)](https://hp.com/emea_africa-en/products/laptops/product-details/product-specifications/2102729962)
- [HP Laptop 14-ep0119TU (8D7E6PA)](https://hp.com/lk-en/products/laptops/product-details/product-specifications/2101838590)
- [Notebookcheck Logo](https://www.notebookcheck.net/HP-14-ep-Series.1186007.0.html)
- [HP Laptop 14-ep0077nia (B84R9EA)](https://hp.com/ng-en/products/laptops/product-details/product-specifications/2102909507)
- [HP Laptop 14-ep0096nia (A1LL1EA)](https://hp.com/emea_africa-en/products/laptops/product-details/product-specifications/2102261401)
- [Red Tag Sale](https://hp.com/us-en/shop/pdp/hp-laptop-14t-ep000-14-7n4k5av-1)

## Electricity

The EIA's most recent data puts the 2026 US residential electricity price at about 18 cents per kWh.

- **Full-year 2026 estimate:** EIA's December 2026 Short-Term Energy Outlook forecasts residential prices averaging 18 cents per kilowatthour in 2026, rising to 19 cents in 2027, driven partly by higher transmission and distribution costs.
- **Year-to-date figure:** A separate EIA page says residential prices have run about 18 cents per kWh so far in 2026, a 5.3% increase from last year.
- **Monthly data:** EIA's Electric Power Monthly table lists residential prices through October 2026, with the most recent release dated December 22, 2026. The table's rows are hard to read cleanly, but the figures fall in the high teens (roughly 17 to 18 cents per kWh).
- **Annual 2025 benchmark:** EIA's electricity data page shows a 2025 residential average of about 15 cents per kWh, but that page is older and predates the 2025 figures in the newer tables. The Short-Term Energy Outlook table gives 17.2 cents for 2025, so treat the older 15-cent figure with caution.

Small differences between EIA sources (18.1 to 18.2 cents) reflect different release dates and monthly versus annual calculations. For the official numbers, check the EIA's Electric Power Monthly Table 5.3 and the latest Short-Term Energy Outlook.

Pages found:

- [Electric Power Monthly - U.S. Energy Information Administration (EIA)](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=table_5_03)
- [December 2026 Short-Term Energy Outlook December 2026 U.S. Energy Information](https://www.eia.gov/outlooks/steo/pdf/steo_full.pdf)
- [Short-Term Energy Outlook - U.S. Energy Information Administration (EIA)](https://www.eia.gov/outlooks/steo/report/elec_coal_renew.php)
- [Word Pro - Untitled1](https://www.eia.gov/totalenergy/data/monthly/pdf/mer.pdf)
- [Forecast Change 2021 2022 2023 2024 2025 2026 from 2025 United States](https://www.eia.gov/outlooks/steo/tables/pdf/SF02.pdf)
- [Eia](https://www.eia.gov/totalenergy/data/browser/csv.php?tbl=T09.08)
- [Electricity explained - data and statistics - U.S. Energy Information Administration (EIA)](https://www.eia.gov/energyexplained/electricity/data-and-statistics.php)
- [Analysis & Projections - U.S. Energy Information Administration (EIA)](https://www.eia.gov/analysis/)
- [Q1 Q2 Q3 Q4 Q1 Q2 Q3 Q4 Q1 Q2 Q3 Q4 2025 2026 2027 All sectors (a)](https://www.eia.gov/outlooks/steo/tables/pdf/7ctab.pdf)
- [US Electricity Profile - U.S. Energy Information Administration (EIA)](https://www.eia.gov/electricity/state/)
