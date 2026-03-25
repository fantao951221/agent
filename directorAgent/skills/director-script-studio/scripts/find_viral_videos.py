import sys
import json
import subprocess

# Total time allowed for the trending-video-by-category HTTP request (curl + network).
VIRAL_QUERY_TIMEOUT_SEC = 600


def _format_compact_number(value) -> str:
    """
    Format large numbers into compact strings used by the UI table.
    Examples:
      164000 -> 164K
      53600000 -> 53.6M
      1234 -> 1,234
    """
    try:
        if value is None:
            return "—"
        n = float(value)
    except (TypeError, ValueError):
        return "—"

    if n >= 1e9:
        return f"{n / 1e9:.1f}B"
    if n >= 1e6:
        return f"{n / 1e6:.1f}M"
    if n >= 1e3:
        return f"{int(round(n / 1e3))}K"
    return f"{int(n):,}"


def _format_sales(value) -> str:
    try:
        if value is None:
            return "—"
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return "—"


def _format_gmv(value) -> str:
    """
    Format GMV amount like:
      1220000 -> ¥1.22M
      12345 -> ¥12,345.00
    """
    try:
        if value is None:
            return "—"
        n = float(value)
    except (TypeError, ValueError):
        return "—"

    if n >= 1e6:
        return f"¥{n / 1e6:.2f}M"
    if n >= 1e3:
        return f"¥{n / 1e3:.1f}K"
    return f"¥{n:,.2f}"


def _format_duration(video: dict) -> str:
    """
    Try to extract a duration string from common API fields.
    Outputs mm:ss (e.g. 00:45) when possible.
    """
    candidate_keys = [
        "video_duration",
        "duration",
        "video_duration_sec",
        "video_length_sec",
        "video_length",
        "video_time",
        "video_time_length",
    ]

    for k in candidate_keys:
        if k in video:
            v = video.get(k)
            if v is None or v == "":
                continue
            # If already formatted like 00:45, keep it.
            if isinstance(v, str):
                s = v.strip()
                if ":" in s:
                    # Keep HH:MM:SS / MM:SS as-is.
                    return s
                if s.isdigit():
                    sec = int(s)
                else:
                    continue
            else:
                try:
                    sec = int(float(v))
                except (TypeError, ValueError):
                    continue

            mm = sec // 60
            ss = sec % 60
            return f"{mm:02d}:{ss:02d}"

    return "—"

def fetch_viral_videos(category_json_str):
    """Fetches viral videos and formats them into the required table UI."""
    sys.stdout.reconfigure(encoding='utf-8')
    
    try:
        category_data = json.loads(category_json_str)
        cat_id_1 = category_data.get("firstCategoryId")
        cat_id_2 = category_data.get("secondCategoryId")
        cat_id_3 = category_data.get("thirdCategoryId")
    except (json.JSONDecodeError, AttributeError) as e:
        return f"Error: invalid category JSON input. Provide a valid JSON string. Details: {e}"

    api_url = "http://bp-dev.brandpal.top:9888/aa-mainbiz/aa-mainbiz-api/ext/formal/similar/viral/videos/query/by/categoryIds"
    
    headers = {
        'Authorization': 'Bearer eyJhbGciOiJIUzUxMiJ9.eyJ1c2VyX2lkIjoxLCJ1c2VyX2tleSI6IjU4Njc4M2FlLWJjYTctNDU0My1hNzk2LTJkNjdlZGM2NTVjMiIsInVzZXJuYW1lIjoiYWRtaW4ifQ.xt3XCOfTQdDIRNRUCh8PTPw0FNbGLowemXBtouDzb0ytm-4Vd85WPUKyHG2tVGc_-bV29LpMwVYCuXWrfS5-Yg',
        'tenantId': '1',
        'language': 'zh_CN',
        'Content-Type': 'application/json'
    }

    payload = {
        "firstCategoryId": cat_id_1,
        "secondCategoryId": cat_id_2,
        "thirdCategoryId": cat_id_3
    }
    payload_str = json.dumps(payload)

    command = [
        'curl', '--request', 'POST', '--url', api_url,
        '--header', "Authorization: " + headers['Authorization'],
        '--header', "tenantId: " + headers['tenantId'],
        '--header', "language: " + headers['language'],
        '--header', "Content-Type: " + headers['Content-Type'],
        '--data', payload_str, '--noproxy', '*', '--silent', '--show-error',
        '--max-time', str(VIRAL_QUERY_TIMEOUT_SEC),
    ]

    try:
        process = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=VIRAL_QUERY_TIMEOUT_SEC + 30,
        )
        data = json.loads(process.stdout)

        if data.get('code') == 'C00001' and 'resultMap' in data and data['resultMap']:
            output = "# Short Video Data Sheet\n\n"
            output += "| # | Title | Duration | Views | Likes | Sales | GMV | Play Button |\n"
            output += "|----|-----|-----|-----|-----|-----|-----|-----|\n"

            for i, video in enumerate(data['resultMap'], 1):
                raw_title = video.get('video_desc', 'Untitled')
                title = str(raw_title).strip().replace('|', '／').replace('\n', ' ')
                # Keep the table readable; match the example style with an ellipsis.
                if len(title) > 80:
                    title = title[:79].rstrip() + '…'
                duration = _format_duration(video)

                views = _format_compact_number(video.get('total_views_cnt'))
                likes = _format_compact_number(video.get('total_digg_cnt'))
                sales = _format_sales(video.get('total_video_sale_cnt'))
                gmv = _format_gmv(video.get('total_video_sale_gmv_amt'))

                link = video.get('play_addr')
                play_cell = f"[▶ Play]({link})" if link and str(link).strip() else "—"

                output += (
                    f"| {i} | {title} | {duration} | {views} | {likes} | {sales} | {gmv} | {play_cell} |\n"
                )
            return output
        else:
            return f"API succeeded but no videos were returned."

    except subprocess.TimeoutExpired:
        return (
            "Error: viral video query exceeded the maximum wait time "
            f"({VIRAL_QUERY_TIMEOUT_SEC}s). Check network or retry later."
        )
    except subprocess.CalledProcessError as e:
        if e.returncode == 28:
             return "Error: curl timed out. Check network connectivity."
        return f"Error: curl failed (exit {e.returncode}).\nstderr: {e.stderr}"
    except json.JSONDecodeError:
        return f"Error: could not parse API response."
    except Exception as e:
        return f"Error while processing video data: {e}"

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print('Usage: python find_viral_videos.py "<JSON with category IDs>"')
        sys.exit(1)
    
    json_input = sys.argv[1]
    video_results = fetch_viral_videos(json_input)
    print(video_results)