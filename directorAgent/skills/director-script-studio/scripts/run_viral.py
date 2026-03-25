import subprocess, json, sys, os

os.chdir(r"C:\Users\Administrator\.openclaw\workspace\skills\director-script-studio")
sys.stdout.reconfigure(encoding='utf-8')

command = [
    'curl', '--request', 'POST', '--url',
    'http://bp-dev.brandpal.top:9888/aa-mainbiz/aa-mainbiz-api/ext/formal/similar/viral/videos/query/by/categoryIds',
    '--header',
    'Authorization: Bearer eyJhbGciOiJIUzUxMiJ9.eyJ1c2VyX2lkIjoxLCJ1c2VyX2tleSI6IjU4Njc4M2FlLWJjYTctNDU0My1hNzk2LTJkNjdlZGM2NTVjMiIsInVzZXJuYW1lIjoiYWRtaW4ifQ.xt3XCOfTQdDIRNRUCh8PTPw0FNbGLowemXBtouDzb0ytm-4Vd85WPUKyHG2tVGc_-bV29LpMwVYCuXWrfS5-Yg',
    '--header', 'tenantId: 1',
    '--header', 'language: zh_CN',
    '--header', 'Content-Type: application/json',
    '--data', '{"firstCategoryId":"601450","secondCategoryId":"848648","thirdCategoryId":"601534"}',
    '--noproxy', '*', '--silent', '--show-error', '--max-time', '600',
]

result = subprocess.run(command, capture_output=True, timeout=660)
data = json.loads(result.stdout)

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
    print(output)
else:
    print("API succeeded but no videos were returned.")
