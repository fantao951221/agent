import subprocess, json, sys, io
sys.stdout.reconfigure(encoding='utf-8')

cmd = [
    'curl.exe', '--request', 'POST',
    '--url', 'http://bp-dev.brandpal.top:9888/aa-mainbiz/aa-mainbiz-api/ext/formal/similar/viral/videos/query/by/categoryIds',
    '--header', 'Authorization: Bearer eyJhbGciOiJIUzUxMiJ9.eyJ1c2VyX2lkIjoxLCJ1c2VyX2tleSI6IjU4Njc4M2FlLWJjYTctNDU0My1hNzk2LTJkNjdlZGM2NTVjMiIsInVzZXJuYW1lIjoiYWRtaW4ifQ.xt3XCOfTQdDIRNRUCh8PTPw0FNbGLowemXBtouDzb0ytm-4Vd85WPUKyHG2tVGc_-bV29LpMwVYCuXWrfS5-Yg',
    '--header', 'tenantId: 1',
    '--header', 'language: zh_CN',
    '--header', 'Content-Type: application/json',
    '--data', '{"firstCategoryId":"601450","secondCategoryId":"849416","thirdCategoryId":"874120"}',
    '--noproxy', '*', '--silent', '--show-error',
    '--max-time', '600',
]

try:
    r = subprocess.run(cmd, capture_output=True, timeout=660)
    stdout = r.stdout
    if stdout is None:
        stdout = b''
    text = stdout.decode('utf-8', errors='replace')
    data = json.loads(text)
    if data.get('code') == 'C00001' and 'resultMap' in data and data['resultMap']:
        for i, video in enumerate(data['resultMap'], 1):
            title = video.get('video_desc', 'Untitled').strip()
            link = video.get('play_addr')
            play_btn = f"[▶️ Play]({link})" if link and link.strip() else "(no play link)"
            print(f"- [ ] **{i}. {title}** {play_btn}")
            print(f"  - **Views**: {video.get('total_views_cnt', 0):,}")
            print(f"  - **Likes**: {video.get('total_digg_cnt', 0):,}")
            print(f"  - **Sales**: {video.get('total_video_sale_cnt', 0):,}")
            gmv = video.get('total_video_sale_gmv_amt', 0)
            if gmv:
                print(f"  - **GMV**: ¥{gmv:,.2f}")
            print()
    else:
        print(f"No videos returned. Response snippet: {text[:500]}")
except Exception as e:
    print(f"Error: {e}")
    stderr = r.stderr
    if stderr:
        print(f"stderr: {stderr.decode('utf-8', errors='replace')[:2000]}")
    print(f"stdout snippet: {text[:2000] if 'text' in dir() else 'N/A'}")
