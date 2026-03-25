import sys
import json
import subprocess

# Total time allowed for the trending-video-by-category HTTP request (curl + network).
VIRAL_QUERY_TIMEOUT_SEC = 600

def fetch_viral_videos(category_json_str):
    """Fetches viral videos and formats them with checkboxes and play buttons."""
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
            output = "Trending videos in this category:\n\n"
            for i, video in enumerate(data['resultMap'], 1):
                title = video.get('video_desc', 'Untitled').strip()
                link = video.get('play_addr')
                play_button = f"[▶️ Play]({link})" if link and link.strip() else "(no play link)"

                output += f"- [ ] **{i}. {title}** {play_button}\n"
                output += f"  - **Views**: {video.get('total_views_cnt', 0):,}\n"
                output += f"  - **Likes**: {video.get('total_digg_cnt', 0):,}\n"
                output += f"  - **Sales**: {video.get('total_video_sale_cnt', 0):,}\n"
                gmv = video.get('total_video_sale_gmv_amt', 0)
                if gmv:
                    output += f"  - **GMV**: ¥{gmv:,.2f}\n"
                output += "\n"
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