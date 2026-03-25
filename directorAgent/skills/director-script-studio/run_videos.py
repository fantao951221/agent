import sys
import json
sys.argv = ['', '{"firstCategoryId":"601739","secondCategoryId":"909320","thirdCategoryId":"601990"}']
exec(open('scripts/find_viral_videos.py').read())