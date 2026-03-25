import sys
import json
sys.argv = ['find_viral_videos.py', '{"firstCategoryId":"601450","secondCategoryId":"849416","thirdCategoryId":"874120"}']
exec(open('scripts/find_viral_videos.py').read())
