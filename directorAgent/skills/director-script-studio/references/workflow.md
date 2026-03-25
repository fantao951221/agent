# Product Analysis Workflow Guide

## Table of Contents
1. [Step 1: Product Intake](#step-1-product-intake)
2. [Step 2: Category Path Resolution](#step-2-category-path-resolution)
3. [Step 3: Core Selling Point Extraction](#step-3-core-selling-point-extraction)
4. [Step 4: Product Analysis Report](#step-4-product-analysis-report)
5. [Step 5: Trending Video Search and Display](#step-5-trending-video-search-and-display)
6. [Step 6: Video Download and Analysis](#step-6-video-download-and-analysis)
7. [Step 7: Multi-Video Comparison](#step-7-multi-video-comparison)
8. [Step 8: Ask to Generate Scripts](#step-8-ask-to-generate-scripts)
9. [Step 9: Generate 2 English Shoppable Scripts](#step-9-generate-2-english-shoppable-scripts)
10. [Step 10: Ask to Generate Storyboard](#step-10-ask-to-generate-storyboard)
11. [Step 11: Generate Storyboard Tables](#step-11-generate-storyboard-tables)
12. [Fallback Copy Standards](#fallback-copy-standards)
13. [Mandatory Rules](#mandatory-rules)

---

## Step 1: Product Intake

### Session Start Rule (Mandatory)
- For every new conversation or new product request, start from Step 1.
- Before starting Step 1, present the following checklist to the user, then start executing Step 1:
  - [ ] Step 1: Analyze the product input
  - [ ] Step 2: Query hot competitor viral videos for the product
  - [ ] Step 3: Analyze the selected reference viral videos → derive product highlights + key video takeaways
  - [ ] Step 4: Generate script options based on the analysis + your product description
  - [ ] Step 5: Convert scripts into storyboard narration/shot-by-shot copy
- Before entering each major step (Steps 2 to 7, and Steps 9 to 11), send a short English status line describing what you are about to do (e.g. “Starting Step 2: resolving category path…”). Do not name any skill.
- Do not skip earlier steps by default.
- Only skip when the user explicitly and strongly asks to skip.

### Input Handling
- Parse product name and selling points.
- If selling points are missing, infer from product context.

---

## Step 2: Category Path Resolution

### Category tree index (mandatory)
- Category matching uses **`references/category_tree.json`** only (no runtime parsing of `echotik_sales_category.txt`).
- The JSON includes:
  - **`nodes`**: flat index; each node has `children` (child IDs, sorted by name)
  - **`root_ids`**: top-level category IDs (`parent_id` = `"0"`)
  - **`name_to_id`**: lowercase name → ID (last wins on duplicates)
  - **`tree`**: **nested** tree — same data as a hierarchy of `{ category_id, category_name, category_level, children[] }` from each root (for browsing / context); built with cycle guards if the source ever regresses
  - **`version`**: `2` = includes nested `tree` (after removing invalid `parent_id == category_id` rows from source)
  - **`tree_depth`**: `3` for current Echotik data (root → L2 → L3 leaves)
  - **`level_counts`**: node counts per `category_level`
- **`find_category_path.py`** resolves paths from `nodes` + `name_to_id` only (fast).
- **Rebuild** after editing the source list:

```bash
python scripts/build_category_tree.py
```

### Command
```bash
python scripts/find_category_path.py "<product category name>"
```

### Script Output (Internal)
```json
{
  "display_path": "LEVEL_1 > LEVEL_2 > LEVEL_3",
  "firstCategoryId": "600001",
  "secondCategoryId": "600002",
  "thirdCategoryId": "600003"
}
```

### Display Rule
- Show category names only in UI.
- Never expose category IDs in UI.

---

## Step 3: Core Selling Point Extraction

### Dimensions
- Product function and key features
- User pain-point resolution
- Differentiation vs alternatives

### Count
- Extract 3-5 core selling points.

---

## Step 4: Product Analysis Report

```markdown
## Product Analysis Report

### Basic Product Info
- **Product Name**: {product_name}
- **Product Category**: {level_1_name} > {level_2_name} > {level_3_name}

### Core Selling Points
- 🔥 **{point_1}**: {description}
- 🔥 **{point_2}**: {description}
- 🔥 **{point_3}**: {description}
```

### Category Confirmation (mandatory)
- After Step 2 matching and after rendering this product analysis report, ask the user to confirm the matched category.
- Show only the category *names* (the matched `LEVEL_1 > LEVEL_2 > LEVEL_3` display path), never category IDs.
- Ask (English, user-facing):
  `Does this matched product category look correct? Reply "Yes" to continue to trending video search. If not, share more specific product details (exact type, key function/features, and/or intended use) and I will re-run category matching immediately.`
- If the user says it does not look correct, rerun Step 2 and Step 4 (category matching + product analysis report) until the user confirms.

---

## Step 5: Trending Video Search and Display

### Entry requirement (mandatory)
- Step 5 must only start after the user confirms the matched product category from Step 4.
- If the category is not correct, ask for more specific product details and rerun Step 2 + Step 4 for an updated category match; do not proceed to trending video search.

### Timeout (mandatory)
- **Viral list API** (`find_viral_videos.py`): allow up to **10 minutes (600 seconds)** for the HTTP request (`curl --max-time 600` and matching `subprocess` timeout). Tell the user the query can take a while; use the minute-heartbeat rule if the UI run spans more than ~60s waiting on this call.

### Command
```bash
python scripts/find_viral_videos.py '{"firstCategoryId":"...","secondCategoryId":"...","thirdCategoryId":"..."}'
```

### Fixed Display Format (UI)

Every trending video list must use this exact table format. The Play control is mandatory: the `Play Button` cell must contain a markdown link like `[▶ Play](play_url)` so clicking opens the video (no naked URL in the visible text).

Full list display rule (mandatory):
- Always display **all** trending videos returned by `find_viral_videos.py` in the table. Do not truncate/filter the table just because you recommend some items.
- If you want to recommend which items to analyze, reference the corresponding `#` numbers in separate English text after the table; the full table must remain unchanged.

Play Button visibility rule (mandatory):
- The table must always include the `Play Button` column.
- For rows where `play_url` is missing/empty, put `—` (or `(no play link)`) in the `Play Button` cell so the Play Button control is still visible for every row.

```markdown
# Short Video Data Sheet

| # | Title | Duration | Views | Likes | Sales | GMV | Play Button |
|----|-----|-----|-----|-----|-----|-----|-----|
| 1 | 🔥🔥Earbuds works great Highly recommend this Ai wireless… | 00:45 | 53.6M | 164K | 60,745 | ¥1.22M | [▶ Play](https://example.com/watch) |
```

If a video has no play URL, use `(no play link)` or `—` as plain text in the `Play Button` cell.

### Link Rule
- Store each `play_url` internally for download and analysis after the user picks indices.
- In the list UI, expose the URL only inside `[▶ Play](play_url)`—never paste the raw URL as standalone text in the message body.

### Follow-up Prompt
`Reply with the video numbers from the # column you want analyzed, separated by commas (for example: 1,3,5). If you do not want analysis, reply "No".`

---

## Step 6: Video Download and Analysis

### Downloader (mandatory)
- For every selected play URL, **download** must follow **`yt-dlp-downloader`** ([`../../yt-dlp-downloader-skill/SKILL.md`](../../yt-dlp-downloader-skill/SKILL.md) — **yt-dlp-downloader-skill**): yt-dlp commands, cookies guidance, paths.
- **Do not** use other download methods first (e.g. raw `curl`/`wget`, ad-hoc HTTP). **Exception:** only after that path has **explicitly** reported **download failure** or **timeout** for that URL may you try an alternative or apply Step 6 fallbacks.

### Analyzer (mandatory)
- After download succeeds, **video content analysis** must follow **`gemini-video-analyzer`** ([`../../gemini-video-analyzer/SKILL.md`](../../gemini-video-analyzer/SKILL.md)): e.g. `scripts/analyze.py`, `GOOGLE_AI_API_KEY`, prompts per that skill.
- **Do not** use other analysis approaches first (other multimodal APIs, vision-only frame pipelines, etc.). **Exception:** only after **gemini-video-analyzer** has **explicitly** reported **analysis failure** or **timeout** for that run may you try an alternative or apply Step 6 fallbacks.
- Map results into the Step 6 **English** skeleton (🖥️ Video Content Summary / 🔥 Viral Hooks Summary / 📝 Video Script table); in `analyze.py` prompts, ask for English facts that fill **Lead**, **Creative concept**, **Test / demo process**, **Result**, hook lines, and table rows (`Time` \| `Content` \| `Dialogue & on-screen copy`).

### Timeout (mandatory)
- **Per video:** Allow up to **20 minutes (1200 seconds)** for **download + analysis** combined before treating the step as timed out or failed.
- Configure invoking tools accordingly (e.g. subprocess timeout, HTTP client timeout, `curl --max-time 1200` where applicable). The **trending-video list** call (Step 5) uses **600s**; download + analysis uses **1200s per video** as above.

### Minute heartbeat (mandatory)
- While download or analysis may run longer than **60 seconds**, send the user a **short English update at least every 60 seconds** describing current work (ordinal video, phase: downloading vs analyzing). Do not mention skill names.
- If the chat UI batches tool calls into a single assistant turn, **split work** (e.g. one video per turn, or download then analyze in separate turns) so a fresh status line can appear before each batch.

### Flow
- Parse user-selected indices
- Resolve matching links from internal results
- Save selected links in background (comma-separated)
- For each URL: **download** via **yt-dlp-downloader-skill** (unless it already failed/timed out for that URL), then **analyze** the saved file with **gemini-video-analyzer** (unless it already failed/timed out for that run)
- Output merged result: **English** dismantling report per **Analysis Output Skeleton** below (per video, then comparison if ≥2).

### Analysis Output Skeleton (mandatory — English)

**Language:** Headings, labels, table headers, and body for Step 6 must be **English only** (full-document English user copy alignment).

```markdown
## 🖥️ Video Content Summary

(One-sentence overview: format, product, or topic.)

- **Lead**: …
- **Creative concept**: …
- **Test / demo process**:
  1. …
  2. …
  3. …
- **Result**: …

## 🔥 Viral Hooks Summary

1. **Creative test**: …
2. **Twist / reversal**: …
3. **Visual contrast**: …
4. **Surprise ending**: …

## 📝 Video Script

| Time | Content | Dialogue & on-screen copy |
| --- | --- | --- |
| 0:00-0:05 | … | … |

(Closing paragraph in English: commerce logic, conversion path, or video archetype—e.g. typical TikTok Shop short.)
```

- **Multi-video:** Repeat the full three sections per video (use `### Video 1`, `### Video 2`, …), then append the Step 7 comparison table.

---

## Step 7: Multi-Video Comparison

If selected videos >= 2, output this table:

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
- First Test Script Strategy: {one_line_strategy}
```

---

## Step 8: Ask to Generate Scripts

After analysis, ask:

`Do you want me to generate a shoot-ready commerce script based on this analysis?`

---

## Step 9: Generate 2 English Shoppable Scripts

### Trigger
- User explicitly confirms script generation.

### Required Inputs
- Step 3 selling points
- Step 6 analysis results
- Step 7 comparison/recommendation (if any)

### Script Generation Plan (mandatory)
Before generating any scripts, show this English checklist to the user:

```markdown
### Script Generation Plan
- [ ] Step 1: Analyze the product input
- [ ] Step 2: Query hot competitor viral videos for the product
- [ ] Step 3: Analyze the selected reference viral videos → derive product highlights + key video takeaways
- [ ] Step 4: Generate script options based on the analysis + your product description
- [ ] Step 5: Convert scripts into storyboard narration/shot-by-shot copy
```

Then run steps in order. After each step completes, update the checklist by marking the completed step as `[x]` (leave the rest as `[ ]`) before starting the next step.

The final script output message must contain only the 2 scripts (no extra explanation).

### Output Rules
- The final script output message must contain only the 2 scripts (no extra explanation)
- Generate exactly 2 shoppable scripts
- Follow this prompt format:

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
# WaterH (Boost)
...
```

---

## Step 10: Ask to Generate Storyboard

After script generation, ask:

`Do you want me to generate a shoot-ready storyboard based on these scripts?`

---

## Step 11: Generate Storyboard Tables

### Trigger
- User explicitly confirms storyboard generation.

### Prompt
```text
Based on short-video production logic, break the scripts into storyboard modules including shot number, duration, visual content, camera movement, sound/voice-over, and shooting tips. Align with warm close-up lighting and atmospheric presentation. Ensure each shot matches narration rhythm precisely for direct filming and editing use. Output as tables.
```

### Output Requirements
- Table format only
- Must include: shot number, duration, visual content, camera movement, sound/voice-over, shooting tips
- Match warm close-up and atmospheric style
- Precisely align shot rhythm and narration rhythm

### Storyboard Example Template (Reusable)

Baroque Heart Necklace Short Video Storyboard  
Theme: Why Baroque? Why Gold-Plated Silver? | Style: upbeat healing, niche light-luxury, mini educational | Duration: ~60s | Lighting: warm soft light | Quality: HD close-up, clean texture

#### Part 1 Hook (0-8s)

| Shot # | Visual Content | Camera Movement | Voiceover | Sound/BGM | Duration | Shooting Tip |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hand close-up holding necklace; warm reflection | Static close-up + slow tilt | Everyone asks me about this necklace. | Soft luxury BGM + metal shine SFX | 0-4s | Avoid highlight clipping |
| 2 | Slight pull-back with clean background | Slow push-in | Let me break down why this is different in 60 seconds. | BGM continue | 4-8s | Friendly delivery |

### Universal Blank Storyboard Template (Header + Placeholders)

Use this for non-jewelry products while keeping identical structure.

`{product_name}` Short Video Storyboard  
Theme: `{theme}` | Style: `{style}` | Duration: `{duration}` | Lighting: `{lighting}` | Quality: `{quality}`

#### Part 1 Hook (`{time_range}`)
| Shot # | Visual Content | Camera Movement | Voiceover | Sound/BGM | Duration | Shooting Tip |
| --- | --- | --- | --- | --- | --- | --- |
| `{1}` | `{hook_visual}` | `{movement}` | `{hook_line}` | `{audio}` | `{0-3s}` | `{tip}` |
| `{2}` | `{bridge_visual}` | `{movement}` | `{bridge_line}` | `{audio}` | `{3-8s}` | `{tip}` |

#### Part 2 Product Show (`{time_range}`)
| Shot # | Visual Content | Camera Movement | Voiceover | Sound/BGM | Duration | Shooting Tip |
| --- | --- | --- | --- | --- | --- | --- |
| `{3}` | `{point_1_visual}` | `{movement}` | `{point_1_line}` | `{audio}` | `{8-16s}` | `{tip}` |
| `{4}` | `{point_2_visual}` | `{movement}` | `{point_2_line}` | `{audio}` | `{16-28s}` | `{tip}` |
| `{5}` | `{point_3_visual}` | `{movement}` | `{point_3_line}` | `{audio}` | `{28-40s}` | `{tip}` |
| `{6}` | `{scene_or_proof}` | `{movement}` | `{value_line}` | `{audio}` | `{40-52s}` | `{tip}` |

#### Part 3 CTA (`{time_range}`)
| Shot # | Visual Content | Camera Movement | Voiceover | Sound/BGM | Duration | Shooting Tip |
| --- | --- | --- | --- | --- | --- | --- |
| `{7}` | `{trust_visual}` | `{movement}` | `{summary_line}` | `{audio}` | `{52-56s}` | `{tip}` |
| `{8}` | `{cta_visual}` | `{movement}` | `{cta_line}` | `{audio}` | `{56-60s}` | `{tip}` |

---

## Fallback Copy Standards

Use fixed fallback copy in these cases:

1) **Category resolution failed**  
`I could not confidently match the category yet. I will continue with selling-point analysis first. If you want, share a more specific use case or audience and I will retry category matching immediately.`

2) **Trending videos empty**  
`No usable trending videos were found under this category. I can switch to a nearby category and retry, or directly generate scripts based on current selling points. Reply "Switch category" or "Generate scripts".`

3) **Video download failed**  
Single: `One video failed to download. I skipped it and continued analyzing the remaining videos.`  
Multiple: `{n} videos failed to download. I skipped failed items and continued with available videos. I can retry failed videos if you want.`

4) **Video analysis failed**  
`Some videos could not be analyzed right now. I have already returned analysis and recommendations for available videos. I can retry failed items if needed.`

5) **Invalid index selection**  
`The video indices are invalid. Please reply with valid numbers from the list (for example: 1,3,5), or reply "No" to stop video analysis.`

6) **End-to-end chain unavailable**  
`The video pipeline is currently unavailable. I can switch to script generation based only on product selling points so you can keep moving. Reply "Continue script generation" to proceed.`

Fallback constraints:
- Keep copy concise and actionable
- Never expose category IDs, raw video URLs, or internal stack traces
- Always provide a clear next user action

---

## Mandatory Rules

1. All user-facing copy must be **English**, including Step 6 dismantling: use `## 🖥️ Video Content Summary`, `## 🔥 Viral Hooks Summary`, `## 📝 Video Script`, and table columns **Time | Content | Dialogue & on-screen copy** only—no Chinese in that block unless the user explicitly requests another language.
2. Follow the workflow order unless user explicitly requests step skipping.
3. Show category names only; never show category IDs.
4. Category resolution must read **`references/category_tree.json`** (rebuild with `python scripts/build_category_tree.py` when `echotik_sales_category.txt` changes).
5. Trending list must include a clickable Play Button markdown link `[▶ Play](play_url)` for every row with a valid URL; do not show naked play URLs as plain text; keep URLs in internal state for the analysis step.
6. Trending video list must keep the fixed table format `# Short Video Data Sheet` with columns `# | Title | Duration | Views | Likes | Sales | GMV | Play Button`.
7. If 2+ videos are analyzed, include comparison table and recommendation.
8. Script generation must output exactly 2 English shoppable scripts only.
9. Storyboard generation must be table-based with required fields.
10. Provide progress updates at each step, and do not mention any skill name.
11. During long steps (>60s expected), send a **status update at least every 60 seconds** until the step completes.
12. Trending viral query (`find_viral_videos.py`): allow up to **10 minutes (600s)** for the HTTP request before timeout/failure.
13. Video download for analysis: **must** use **yt-dlp-downloader-skill** (`yt-dlp-downloader`) first; no other download method unless that path **explicitly** reports **download failure** or **timeout** for that URL.
14. Video content analysis: **must** use **gemini-video-analyzer** on the downloaded file first; no other analyzer unless that skill **explicitly** reports **analysis failure** or **timeout**.
15. Video download + analysis: allow up to **20 minutes (1200s) per video** before timeout/failure.
16. Use fixed fallback copy for exception scenarios.
