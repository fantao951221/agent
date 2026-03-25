---
name: director-script-studio
description: Product analysis and short-video commerce assistant. It maps products to Echotik sales categories using a pre-built tree index (category_tree.json) derived from echotik_sales_category.txt, generates structured reports, and presents a fixed-format trending-video table with a Play Button column. After selection, downloads use yt-dlp-downloader-skill unless that path explicitly fails or times out; video content analysis uses gemini-video-analyzer on the downloaded file unless that skill explicitly fails or times out. Then it outputs video dismantling in fixed **English** sections (🖥️ Video Content Summary, 🔥 Viral Hooks Summary, 📝 Video Script table Time|Content|Dialogue & on-screen copy), generates scripts, and can produce storyboard tables. Use when users need product positioning, viral video breakdowns, script generation, and storyboard-ready production outputs.
---

## Quick Start

### Timeouts and progress (mandatory)
- **Trending video query (Step 5 / `find_viral_videos.py`):** The category viral-list API call may run up to **10 minutes (600 seconds)** before timeout. The script uses `curl --max-time 600` (see `VIRAL_QUERY_TIMEOUT_SEC`). Any agent-invoked equivalent HTTP client for this step should use **≥600s** read/connect timeouts.
- **Video analysis budget:** Treat **download + multimodal analysis** (per selected video) as allowed to run up to **20 minutes (1200 seconds)** before declaring timeout or failure. When invoking shell or HTTP clients for these steps, use **≥1200s** timeouts (for example `subprocess` timeout, `curl --max-time 1200`, or matching client settings on the video-analysis request).
- **Minute heartbeat:** While any step is expected to take **more than ~60 seconds**, keep the user informed: send a **short English status line at least every 60 seconds** (what is running, which video index, e.g. “Still downloading video 2 of 3…”). Do not name any skill. If the UI only allows one assistant message per tool batch, **split work** (e.g. one video per batch) so each turn starts with an elapsed-time status before tools run.

### Video download for analysis (mandatory)
- For **each selected play URL**, fetching the video **must** use **[`yt-dlp-downloader`](../yt-dlp-downloader-skill/SKILL.md)** (**yt-dlp-downloader-skill**): yt-dlp commands, cookies when needed, output paths, errors.
- **Do not** substitute other download methods (e.g. plain `curl`/wget of the play URL, ad-hoc HTTP scripts) **unless** that skill path has **explicitly** ended in **download failure** or **timeout** for that URL. Only then may you try an alternate approach or report failure using the workflow fallbacks.

### Video content analysis (mandatory)
- After a **successful** download, analyze each local video file **only** via **[`gemini-video-analyzer`](../gemini-video-analyzer/SKILL.md)** (e.g. `scripts/analyze.py`, `GOOGLE_AI_API_KEY`, prompts and options as defined there).
- **Do not** replace with other analyzers (other multimodal APIs, frame-by-frame vision-only stacks, transcript-only shortcuts without that skill, etc.) **unless** **gemini-video-analyzer** has **explicitly** reported **analysis failure** or **timeout** for that file/run. Only then may you try an alternative or use Step 6 fallbacks.
- From Gemini (or merged notes), **render the dismantling report entirely in English** using exactly the **Video dismantling output format** below (`##` headings, list labels, table headers, and body copy—no Chinese); stay within the per-video time budget.

Session start policy (mandatory):
- For every new conversation or new product request, always start from Step 1.
- Before starting Step 1, present the following checklist to the user, then start executing Step 1:
  - [ ] Step 1: Analyze the product input
  - [ ] Step 2: Query hot competitor viral videos for the product
  - [ ] Step 3: Analyze the selected reference viral videos → derive product highlights + key video takeaways
  - [ ] Step 4: Generate script options based on the analysis + your product description
  - [ ] Step 5: Convert scripts into storyboard narration/shot-by-shot copy
- Before entering each major processing step (Step 2 to Step 7, and Step 9 to Step 11), send a short English status line describing what you are about to do (e.g. “Starting Step 2: resolving category path…”). Do not name any skill.
- Do not skip prerequisite steps by default.
- Only skip steps when the user explicitly and strongly requests it.

1. Parse product input (name, selling points)
2. Run `python scripts/find_category_path.py "<product category name>"`
3. Generate product analysis report
4. Show the matched product category (display path in names only) and ask the user to confirm it looks correct
5. If category is confirmed, ask whether to search trending videos
6. If confirmed, run `python scripts/find_viral_videos.py "<JSON with category IDs>"`
7. Parse selected video indices and store selected links in comma-separated format (background only)
8. For each selected link: download with **yt-dlp-downloader-skill**, then analyze the file with **gemini-video-analyzer** (see sections above)
9. Output dismantling: Video Content Summary + Viral Hooks Summary + Video Script (English, §3)
10. If user confirms, generate 2 English shoppable scripts based on prior steps
11. Ask whether to generate storyboard script; if confirmed, output storyboard tables

## Interaction Template

**Product Name**: `${product_name}`
**Product Selling Points**: `${product_selling_points}`

## Script Usage

### find_category_path.py

Resolve category path by **exact category name** (case-insensitive) against the tree index:

```bash
python scripts/find_category_path.py "<product category name>"
```

- **Data source:** `references/category_tree.json` — built from `references/echotik_sales_category.txt`. It includes:
  - **`nodes`**: flat map by `category_id`, each with `children` (sorted child IDs)
  - **`root_ids`**: top-level categories (`parent_id` = `"0"`)
  - **`name_to_id`**: lowercase name → ID for lookup
  - **`tree`**: full **nested** hierarchy (roots with recursive `children` objects) for browsing; `find_category_path.py` uses `nodes` + `name_to_id` only
  - **`version`**: schema version (currently `2` when nested `tree` is present)
  - **`tree_depth`**: actual max depth of nested `tree` (Echotik taxonomy is **3**)
  - **`level_counts`**: how many nodes per `category_level` (`1` / `2` / `3`)
- Queries must use this JSON file, not the raw `.txt` at runtime.
- **Regenerate the index** after any change to the source file:

```bash
python scripts/build_category_tree.py
```

Returns: `{"display_path":"...","firstCategoryId":"...","secondCategoryId":"...","thirdCategoryId":"..."}`  
Important: IDs are internal only. Never display category IDs to users.

### build_category_tree.py

Rebuild `references/category_tree.json` from `references/echotik_sales_category.txt` (run from skill root).

### find_viral_videos.py

Fetch trending videos by category IDs. The POST uses **10 minutes** max wall time (`VIRAL_QUERY_TIMEOUT_SEC` / `curl --max-time 600`).
```bash
python scripts/find_viral_videos.py "<JSON containing category IDs>"
```
Important: In the trending video table, each row must include a clickable Play Button as markdown `[▶ Play](play_url)` in the `Play Button` cell so the user can open the video in one click. Do not paste raw URLs as plain text in the table or elsewhere; the URL belongs only inside the link target. Keep the same URLs in internal state for the next analysis step.

## Post-Selection Analysis Flow

### 1) Parse selected links

- User provides indices (for example: `1, 3, 5`)
- Resolve corresponding video play links from internal list
- Store links in background as comma-separated string (do not display)

### 2) Download and analyze videos

- **Download:** each URL **only** via [`yt-dlp-downloader`](../yt-dlp-downloader-skill/SKILL.md) until **download failure** or **timeout**; no other downloader first.
- **Analyze:** each downloaded file **only** via [`gemini-video-analyzer`](../gemini-video-analyzer/SKILL.md) until **analysis failure** or **timeout**; no other analysis stack first.
- For multiple videos, analyze one by one and then output a merged summary
- Use **up to 20 minutes (1200s)** per video for the combined download + analysis phase unless the user sets a shorter limit
- Apply the **minute heartbeat** rule for the whole phase

### 3) Video dismantling output format (mandatory)

**Language:** **English only** for this entire block (headings, labels, table headers, and body—same structure as the reference layout, localized).

**Structure:** three `##` sections with these exact emoji titles, then a one-sentence closing paragraph (also English).

- **§1 — `## 🖥️ Video Content Summary`**
  - One opening sentence: video format + product or topic.
  - Bullet list with bold labels:
    - **`Lead`**: who appears (demographics/persona in brief).
    - **`Creative concept`**: core hook or idea.
    - **`Test / demo process`**: nested **ordered** sub-list `1.` `2.` `3.` … in chronological order.
    - **`Result`**: outcome or conclusion shown at the end.
- **§2 — `## 🔥 Viral Hooks Summary`**
  - Ordered list `1.`–`4.` (minimum **3** items, typically **4**). Each line: `1. **Label**: explanation` (labels may include **Creative test**, **Twist / reversal**, **Visual contrast**, **Surprise ending**—adapt to the video).
- **§3 — `## 📝 Video Script`**
  - Markdown **table**; header row must be exactly **`Time`** | **`Content`** | **`Dialogue & on-screen copy`** (fixed column order).
  - `Time`: ranges like `0:00-0:05`. `Content`: shot / action. `Dialogue & on-screen copy`: VO, captions, stickers, on-screen text (emoji allowed).
- **Closing:** After the table, add one short **English** paragraph: e.g. how the piece converts, typical TikTok Shop / short-commerce pattern, or video archetype.

**Multi-video:** For each analyzed video, output the **full three-section template** in order; optionally prefix with `### Video 1` / `### Video 2` … Then append §4 multi-video comparison.

### 4) Multi-video comparison (mandatory when >=2 videos)

If 2+ videos are selected, append this comparison block:

```markdown
## Multi-Video Replication Comparison

| Dimension | Shared Hooks (Reusable) | Differentiated Hooks (A/B Test) | Reusable Script Segment |
| --- | --- | --- | --- |
| Opening Hook (0-3s) | ... | ... | ... |
| Demo Structure | ... | ... | ... |
| Proof Delivery | ... | ... | ... |
| Conversion Closing | ... | ... | ... |
```

Then append:

```markdown
## Replication Recommendation
- Recommended Priority Direction: {direction}
- Why: {reason}
- First Test Script Strategy: {one-line strategy}
```

### 5) Mandatory follow-up after analysis

Ask:

`Do you want me to generate a shoot-ready commerce script based on this analysis?`

### 6) Script generation after user confirmation (mandatory)

If user confirms, generate scripts based on:
- Step 3 core selling points
- Step 6 analysis outputs
- Step 7 comparison outputs (if available)

Before generating any script, show the user this English plan checklist, then run steps in order:

```markdown
### Script Generation Plan
- [ ] Step 1: Analyze the product input
- [ ] Step 2: Query hot competitor viral videos for the product
- [ ] Step 3: Analyze the selected reference viral videos → derive product highlights + key video takeaways
- [ ] Step 4: Generate script options based on the analysis + your product description
- [ ] Step 5: Convert scripts into storyboard narration/shot-by-shot copy
```

If some steps were already completed earlier in the pipeline, mark them as `[x]` immediately when showing the checklist.

After each sub-step completes, update the checklist marking the completed step as `[x]` before starting the next one.

- Output requirements:
  - The final output message containing the scripts must contain only the 2 scripts (no extra explanation)
  - Generate exactly 2 shoppable short-video scripts
  - Follow the provided prompt format strictly

Script prompt to use:

```text
You are a professional and experienced short video director, specializing in breaking down dynamic visual scenes. You are proficient in camera language, composition, color coordination, and narrative pacing. You excel in providing clear and professional storyboard frameworks for film production, advertising, and animation creation, ensuring that visual expression and narrative logic are both maintained.
## Skill 1: Understand video content and conceptualize storyboards
## Skill 2: Generate and optimize video content scripts

Generate only the English content scripts for 2 shoppable videos of the new product based on the following video duration, new product description, and reference video content requirements. Do not output any other content.

Video duration: ${duration}
Product description:${description}
Viral Hooks:${Viral Hooks}
Refer to the following video content requirements:
Output the markdown results according to the following format:
# WaterH（Boost）

## KEY HIGHLIGHTS
1. **Track water intake**: The WaterH app tracks how much water you drink every single day.
2. **Stay Hydrated**: Touch the screen on the bottle to see your % to goal.
3. **Stay healthy and regular hydration life**: A 360° glowing light ring reminds you and sends a notification to your phone.

### Visual Reference
- Close-up of the numbers changing on the app while drinking.
- Share with your husband/partner to watch his reaction.
- Show hydration moments in different settings—gym, work, car, home.
- LED hydration reminder in action.
- Share your daily water intake or your feelings.

---

## Video 1 — *Does a Smart Bottle Really Make You Drink More? (Workday Test)*

### Part 1 — Hook
- **Must-have action**: Showcase the change of the numbers on the app while drinking (*sip → app ring ticks up*).
- **Necessary scenario**: At your desk or in the car (morning commute).
- **Note**: Set a clear daily goal (e.g., 80 oz) and show the LED glow/push notification when you fall behind.

**Script Reference**
> “Does a smart bottle really make you drink more? Let’s test it during my workday. I set an 80-ounce goal in the app—when the ring glows, I sip, and the progress circle jumps. No more ‘I forgot to hydrate.’”

---

### Part 2 — Product Show
- It lights up to remind you to drink water.
- Introduce the touchscreen (tap to see % to goal).
- Introduce its portable handle for car/commute/gym.
- Charge it like your phone — battery lasts for weeks.
- Quick app intro and share your water-intake progress.

**Script Reference**
> “Visual reminder → action. Every sip is logged automatically and syncs with my Apple Watch/Health. Sleek, easy to carry, and it stays cold all day—this thing is basically a tiny hydration coach.”

---

### Part 3 — Call to Action
- Great gift idea

**Script Reference**
> “Verdict: yes—it does make me drink more. Join my 7-Day Hydration Challenge and track your ring with me. It’s on TikTok Shop—grab yours before the colors sell out!”

---

## Video 2 — *Hydration Streak Challenge: 24 Hours, 4 Check-Ins, Zero Excuses*

### Part 1 — Hook
- Show how this water bottle fits seamlessly into your life and helps you stay hydrated.
- Quick kitchen/car moment: Start timer → “streak day 1.”

**Script Reference**
> “POV: Your bottle won’t stop glowing till you sip. I’m starting a Hydration Streak—4 check-ins today. If the ring glows, I drink. Let’s see if I keep the streak alive.”

---

### Part 2 — Product Show
- Introduction to the app and live intake bar; show streak badge.
- Introduce the light ring that nudges you to drink (**GLOW = GO** overlay).
- Grab it by the handle and head out—fits cup holders.
- Brief touchscreen demo (% to goal).
- Optional gym/outdoor shot showing ice still there after hours.

**Script Reference**
> “9AM commute—glow, sip, logged. 1PM slump—notification, sip, streak +1. 6PM gym—still icy cold, sip, logged. 10PM couch—final glow, last sip—goal reached. Smart nudges + real tracking = zero excuses.”

---

### Part 3 — Call to Action
- Great gift idea

**Script Reference**
> “Be the main character of your hydration era. Start your streak today or gift it to someone who needs a gentle nudge. Link’s below—TikTok Shop has my pick and colors!
```

### 7) Mandatory storyboard follow-up

After scripts are generated, ask:

`Do you want me to generate a shoot-ready storyboard based on these scripts?`

### 8) Storyboard generation after confirmation (mandatory)

If user confirms, generate storyboard with this prompt:

```text
Based on short-video production logic, break the scripts into storyboard modules including shot number, duration, visual content, camera movement, sound/voice-over, and shooting tips. Align with warm close-up lighting and atmospheric presentation. Ensure each shot matches narration rhythm precisely for direct filming and editing use. Output as tables.
```

Storyboard requirements:
- Output as tables
- Must include: shot number, duration, visual content, camera movement, sound/voice-over, shooting tips
- Must reflect: warm close-up lighting and atmospheric style
- Shot rhythm must align with narration rhythm
- Use templates in `references/workflow.md` (example template + universal blank template)

## Output Standards

- Video pipeline: **yt-dlp-downloader-skill** for download; **gemini-video-analyzer** for file analysis; alternate methods only after the corresponding skill **explicitly** fails or times out (download vs analysis respectively)
- Response language: **English** (including Step 6 dismantling: headings, labels, body—**§3**).
- Analysis format: Step 6 see **§3** above; rest see `references/workflow.md`
- Category output: category names only (never show category IDs)
- Video list: fixed table format `# Short Video Data Sheet` with columns `# | Title | Duration | Views | Likes | Sales | GMV | Play Button`. The `Play Button` cell must contain a clickable markdown link `[▶ Play](play_url)` for every row with a valid URL.
- Play Button visibility rule (mandatory): the `Play Button` column must always be present; for rows where `play_url` is missing/empty, put `—` (or `(no play link)`) in the `Play Button` cell so the Play control remains visible for every row.
- Full list display rule (mandatory): always display **all** trending videos returned for this category in the table; recommendations must be expressed in separate English text (e.g., “Consider analyzing videos #2 and #5”) without truncating the table.
- Do not show naked play URLs as plain text; only the Play button link may carry the URL
- After selection: do not print a comma-separated raw URL dump in the UI (internal use only)
- Analysis output must include: **🖥️ Video Content Summary** + **🔥 Viral Hooks Summary** + **📝 Video Script** (English) + closing summary paragraph
- Multi-video (>=2): include comparison table + recommendation
- After script generation: ask about storyboard generation
- After storyboard confirmation: output storyboard tables
- Always provide step-by-step progress updates to user without mentioning any skill name
- During long operations, send a **status line at least every 60 seconds** (minute heartbeat)
- For exceptions, use the fixed fallback copy in `references/workflow.md`

## Notes

- Trending viral query: **10 minutes (600s)** for `find_viral_videos.py` / equivalent HTTP calls
- Per-video download + analysis: allow up to **20 minutes** before timing out; align subprocess/HTTP timeouts with that budget; download via **yt-dlp-downloader-skill**; analysis via **gemini-video-analyzer** on the saved file—each with alternates only after that skill’s explicit failure/timeout
- Follow templates strictly
- Auto-match category by product info by default
- Do not end immediately after video selection; continue full pipeline
- New conversation/new product must start from Step 1 unless user explicitly requests skipping
- Never expose category IDs in UI; never show play URLs as plain text—use the `[▶ Play](url)` pattern inside the `Play Button` cell only
- On errors, use fixed fallback copy and provide clear next action
