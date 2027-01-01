import os,sys
from edl import *
a=lambda s,o:AT[s]+o
c=lambda i,o=0:AT['C1']+o
C=[(1.8,6.2),(6.6,11.0),(11.4,16.4),(16.8,21.4),(21.8,26.0),(26.4,29.3),(29.3,32.2),(32.6,36.7)]
base=[(a('P2',.6),a('P2',4.7)),(a('TITLE',.6),a('TITLE',4.9)),(a('T1',1.3),a('T1',5.6)),(a('T2',.3),a('T2',4.8)),(a('A6',2.0),a('A6',8.7))]
cred=[(AT['C1']+x+.1,AT['C1']+y-.1) for x,y in C]
L={
'en':(["Forty years ago, December 31","Leap Second:\nthe one extra second added to keep our clocks in step with the Earth","Today, December 31","NOTICE\nAt midnight tonight, one second will be added. 23:59:60","To this day, the station clock\nruns one second slow."],None),
'ja':(["40年前、12月31日","閏秒(うるうびょう)\n時計と地球の時間を合わせるために足される、おまけの1秒","今日、12月31日","お知らせ\n今夜0時、1秒が加えられます。23:59:60","あの駅の時計は、\n今も1秒遅れている。"],
 ["製作　Kim Gunhun","脚本・演出　Claude (Anthropic)","人形・セット・アニメーション・撮影・編集　Claude\n音楽・音響　Claude","登場人物\n老いた駅長、若い駅長、母、少女","制作ツール　Blender、Python、FFmpeg\n書体　ナヌム明朝、ナヌムスクエア","この映画の絵と音は、\nすべてAIがコードで作りました。","実在の人物の顔や声、既存の映像や音楽は使っていません。\n「タルジェ駅」は実在しない駅です。","閏秒\n2026年　大韓民国"]),
'zh-Hans':(["四十年前，12月31日","闰秒\n为了让时钟与地球保持同步，额外加上的一秒","今天，12月31日","通知\n今晚零点，将增加一秒。23:59:60","那座车站的时钟，\n至今仍慢一秒。"],
 ["制片　Kim Gunhun","编剧、导演　Claude (Anthropic)","木偶、布景、动画、摄影、剪辑　Claude\n音乐、音效　Claude","角色\n老站长、年轻站长、母亲、少女","制作工具　Blender、Python、FFmpeg\n字体　Nanum Myeongjo、Nanum Square","本片所有画面与声音，\n均由AI用代码制作。","未使用真人的面孔与声音，也未使用现有影像与音乐。\n“Daljae站”是虚构的车站。","闰秒\n2026　韩国"]),
'zh-Hant':(["四十年前，12月31日","閏秒\n為了讓時鐘與地球保持同步，額外加上的一秒","今天，12月31日","通知\n今晚零點，將增加一秒。23:59:60","那座車站的時鐘，\n至今仍慢一秒。"],
 ["製片　Kim Gunhun","編劇、導演　Claude (Anthropic)","木偶、布景、動畫、攝影、剪輯　Claude\n音樂、音效　Claude","角色\n老站長、年輕站長、母親、少女","製作工具　Blender、Python、FFmpeg\n字體　Nanum Myeongjo、Nanum Square","本片所有畫面與聲音，\n均由AI以程式碼製作。","未使用真人的面孔與聲音，也未使用現有影像與音樂。\n「Daljae站」是虛構的車站。","閏秒\n2026　韓國"])}
def ts(x): m=round(x*1000); return f'{m//3600000:02d}:{m//60000%60:02d}:{m//1000%60:02d},{m%1000:03d}'
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
N={'en':'영어_en','ja':'일본어_ja','zh-Hans':'중국어간체_zh-Hans','zh-Hant':'중국어번체_zh-Hant'}
for k,(b,cr) in L.items():
    assert not cr or len(cr)==len(cred)
    q=list(zip(base,b))+(list(zip(cred,cr)) if cr else [])
    open(f'{out}/윤초_자막_{N[k]}.srt','w',encoding='utf-8').write('\n'.join(f'{i}\n{ts(s)} --> {ts(e)}\n{t}\n' for i,((s,e),t) in enumerate(q,1)))
    last=0
    for (s,e),t in q: assert s>=last and e>s and e<TOTAL; last=e; assert all(len(x)<75 for x in t.split('\n')),t
