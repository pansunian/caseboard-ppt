#!/usr/bin/env python3
"""Generate original semantic placeholder diagrams, never traced commercial artwork."""
from html import escape
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'skills/caseboard-ppt/assets/layout-library'
INK='#214b3b'; BG='#f5f2e9'; HERO='#a8beb1'; EVID='#d8e1d8'; ACC='#c3744e'


def text(x,y,value,size=24,color=INK,weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>'


def rect(x,y,w,h,fill,stroke='none'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>'


def line(x1,y1,x2,y2,color=INK,width=2):
    return f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def theme(x,y,lines=('T 主题','核心主张'),size=66,color=INK):
    return ''.join(text(x,y+n*size*1.15,t,size,color,700) for n,t in enumerate(lines))


def photo(x,y,w,h,label,fill=EVID):
    s=rect(x,y,w,h,fill)
    s+=line(x,y+h,x+w,y,'#b1c3b5')+line(x,y,x+w,y+h,'#b1c3b5')
    labels=label.split('|')
    for n,t in enumerate(labels):
        size=min(24,(w-28)/max(len(t),1))
        s+=text(x+14,y+28+n*29,t,size,INK,600 if n==0 else 400)
    return s


def metric(x,y,label='M1',w=220):
    return rect(x,y,w,102,'#f0ddc6')+text(x+16,y+49,label,44,ACC,700)+text(x+16,y+79,'核实结果 · 单位 · 范围',min(18,(w-32)/13))


def person(x,y,w,h,label='H 人物主体'):
    cx=x+w*.5; cy=y+h*.17; rad=min(w*.2,h*.12)
    s=f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="#608b76"/>'
    s+=f'<path d="M{x+w*.13} {y+h} L{x+w*.22} {y+h*.42} Q{cx} {y+h*.19} {x+w*.78} {y+h*.42} L{x+w*.88} {y+h} Z" fill="#608b76"/>'
    return s+text(x+w*.15,y+h*.67,label,24,'#fff9e9',600)


def note(x,y,lines,size=22,color=INK):
    return ''.join(text(x,y+n*(size+9),t,size,color) for n,t in enumerate(lines))


def common(dark=False):
    return rect(0,0,1200,675,INK if dark else BG)+text(42,46,'品牌 / 项目身份',21,'#fff4df' if dark else INK)+text(42,653,'占位参考：H 主视觉  ·  T 主题  ·  M 核实结果  ·  E 对应证据；占位内容不得用于正式交付',16,'#d9e3d8' if dark else '#697a6d')


def layouts():
    data=[]
    def add(id,title,condition,mechanism,s):
        data.append({'id':id,'title':title,'condition':condition,'mechanism':mechanism,'file':id+'.svg','svg':s})
    s=common()+theme(65,190)+theme(88,345,('与人物姿态穿插',),45)
    s+=person(665,82,440,490,'H 身份人物')+note(65,410,['身份与参与方式已确认','简介说明合作与活动价值'])
    s+=metric(65,475,w=225)+metric(310,475,'M2',225)+photo(715,555,185,65,'E1 参与现场')+photo(918,555,220,65,'E2 统计凭据')
    add('P01','身份人物','代言人 / 嘉宾 / 表演者','人物与主题字穿插',s)
    s=common()+photo(42,80,1116,540,'H 真实体验场景',HERO)+person(115,140,360,450,'真实体验者')
    s+=rect(680,110,450,485,'#edf1e8')+theme(715,180,('T 情绪与主题',),47)+note(715,235,['利用照片原有留白','体验细节与反馈靠近画面'])
    s+=metric(715,315,w=190)+photo(925,315,175,102,'E1|调查 / 记录')+photo(715,440,385,125,'E2 真实体验细节与反馈样例')
    add('P02','体验人物','用户 / 学生 / 家庭 / 创作者','环境留白与情绪叙事',s)
    s=common()+person(45,150,290,370,'H1 主体甲')+person(865,150,290,370,'H2 主体乙')+theme(370,210,('T 共同主题',),66)
    s+=note(390,270,['真实关系 / 共同活动','不虚构同框与合作'])+metric(410,350,w=360)
    s+=photo(65,550,330,70,'E1 同场 / 关系证据')+photo(435,550,330,70,'E2 共同执行')+photo(805,550,330,70,'E3 统计记录')
    add('P03','人物关系','双人 / 团队 / 群像 / 合唱','主体关系围合主题',s)
    s=common()+theme(100,155,('T 让物体解释创意',),72)
    s+=rect(490,210,235,325,HERO)+rect(528,238,159,70,'#638775')+text(545,390,'H 产品',40)+text(520,435,'包装 / 道具',28)
    s+=metric(65,250,w=265)+photo(65,375,265,155,'E1|试用 / 派发记录')+note(815,265,['机制简介','产品如何进入场景'])+photo(815,340,320,190,'E2|真实使用细节')
    s+=note(390,590,['轮廓关系组织文字，使用证据支持结果'],20)
    add('O01','产品与道具','产品 / 包装 / 礼盒 / 细节','真实物体居中，机制与结果平衡',s)
    s=common()+theme(65,155,('T 主题沿物体走势展开',),65)+note(65,207,['活动简介 · 落地范围 · 核心亮点'],23)
    s+=rect(120,285,945,210,HERO)+rect(155,315,620,75,'#638775')+rect(800,315,200,75,'#638775')
    s+='<circle cx="290" cy="495" r="42" fill="#436a55"/><circle cx="900" cy="495" r="42" fill="#436a55"/>'
    s+=text(335,448,'H 大型装置 / 载具占位',36)+metric(65,535,w=250)+photo(365,550,220,75,'E1 品牌细节')+photo(610,550,220,75,'E2 运营互动')+photo(855,550,280,75,'E3 落地 / 统计')
    add('O02','大型装置与载具','舞台装置 / 大巴 / 快闪店 / 巨型物料','横向轮廓带动版面',s)
    s=common()+theme(65,152,('T 一个动作，讲清机制',),64)
    s+=photo(65,215,610,300,'H 真实手部 / 动作 / 触点',HERO)+rect(385,280,205,135,'#6f947e')+line(110,385,435,335,ACC,20)
    s+=photo(750,215,385,86,'E1 开始参与')+photo(750,322,385,86,'E2 完成关键操作')+photo(750,429,385,86,'E3 结果与参与记录')
    s+=metric(65,535,w=280)+note(395,570,['机制图与流程图说明如何发生','互动总量由登记或系统统计支持'])
    add('A01','交互动作','投递 / 扫码 / 试饮 / 挑战 / 投票','动作方向连接步骤和结果',s)
    s=common(True)+photo(42,80,1116,455,'H 真实舞台 / 空间全景','#a5b9b0')
    s+=rect(210,260,780,215,'#6b927c')+line(175,245,1025,245,INK,12)+line(210,245,210,475,INK,8)+line(990,245,990,475,INK,8)
    s+=theme(255,185,('T 主题进入空间留白',),60)+text(365,385,'品牌与现场关键证据',32,'#fff7e8')
    s+=photo(65,550,235,70,'E1 执行细节')+photo(320,550,235,70,'E2 统计记录')+metric(700,535,w=230)+note(970,572,['范围 / 场次','注明统计口径'],20,'#fff4df')
    add('S01','舞台与空间','演出 / 校园 / 展区 / 市集 / 地标','环境主导，证据沿场景边缘组织',s)
    s=common()+theme(65,150,('T 共同参与的主题',),66)+photo(65,210,760,305,'H 人群与场地状态',HERO)
    for row in range(5):
        for col in range(10):
            s+=f'<circle cx="{110+col*72+row*4}" cy="{290+row*44}" r="{8+row}" fill="#527761"/>'
    s+=metric(875,215,w=260)+note(875,360,['照片展示规模感','不是精确人数证明'])+photo(875,425,260,195,'E1|签到 / 计数 / 统计')+photo(65,550,360,70,'E2 参与状态')+photo(445,550,380,70,'E3 范围与场地信息')
    add('S02','人群与规模','观众 / 排队 / 集体参与','规模感与数值凭据分工',s)
    s=common()+theme(65,230,('T 主题成形','IDEA FIRST'),105)+note(72,425,['让关键词成为画面；原始执行证明主题如何落地'])
    s+=metric(65,495,w=245)+metric(335,495,'M2',245)+photo(650,495,225,102,'E1|统计凭据')
    s+=photo(925,110,220,145,'E2|执行场景')+photo(925,275,220,145,'E3|执行细节')+photo(925,440,220,145,'E4|参与 / 传播')
    add('T01','主题文字','宣言 / 创意主题 / 文化主张','文字形成主视觉，证据退居一侧',s)
    s=common()+theme(65,145,('T 一条真实的落地路径',),62)
    s+='<path d="M80 425 Q280 230 480 385 T1100 260" fill="none" stroke="#719580" stroke-width="7"/>'
    for x,y,n in [(100,410,'A'),(400,350,'B'),(760,390,'C'),(1090,270,'D')]:
        s+=f'<circle cx="{x}" cy="{y}" r="15" fill="{ACC}"/>'+text(x-10,y-30,n,24)
    s+=photo(65,220,230,115,'E2 节点照片')+photo(370,460,235,115,'E3 节点照片')+photo(750,205,260,115,'E4 节点照片')
    s+=metric(65,500,w=260)+photo(860,490,275,125,'E1|名单 / 时间 / 去重')
    add('R01','路线与覆盖','巡演 / 多校 / 多城 / 分阶段落地','经核实节点形成阅读路径',s)
    s=common()+theme(65,155,('T 用可比证据展示变化',),64)
    s+=photo(65,225,480,260,'H1 / E1 之前 · 同一对象',HERO)+photo(655,225,480,260,'H2 / E2 之后 · 同一对象',HERO)
    s+=line(565,355,630,355,ACC,5)+line(615,345,630,355,ACC,5)+line(615,365,630,355,ACC,5)
    s+=note(65,525,['时间 / 条件 / 基线一致'],22)+metric(655,510,w=240)+photo(915,510,220,102,'E3|测量 / 统计')
    add('C01','前后与变化','同对象前后 / 改善 / 阶段演进','可比材料成对，结果连接变化',s)
    s=common()+theme(65,148,('T 让结果说明价值',),70)+text(75,385,'M1',170,ACC,700)+note(75,445,['核实的核心结果 · 单位 · 范围','指标名称与口径紧邻数字'],27)
    s+=photo(690,215,445,225,'E1 数据凭据|实际后台 / 统计记录')+photo(690,465,210,145,'E2|代表性内容')+photo(925,465,210,145,'E3|执行背景')
    s+=note(75,575,['主题—结果—直接凭据形成同一条论证'],23)
    add('D01','成果与传播','后台数据 / UGC / 报道 / 成果材料','一个核心结果引领证据链',s)
    s=common()+theme(65,145,('T 角色参与主题',),74)
    s+='<ellipse cx="545" cy="380" rx="160" ry="180" fill="#719580"/><circle cx="445" cy="220" r="48" fill="#719580"/><circle cx="650" cy="220" r="48" fill="#719580"/>'
    s+=text(440,375,'H 原始角色',35,'#fff7e8')+note(440,415,['IP / 动物 / 玩偶'],21,'#fff7e8')
    s+=metric(65,260,w=245)+photo(65,395,245,205,'E1|真实角色互动')+photo(855,225,280,180,'E2|执行 / 场景')+photo(855,425,280,175,'E3|统计记录')
    add('K01','IP 与非人物角色','品牌 IP / 吉祥物 / 动物 / 玩偶','角色轮廓与主题相连',s)
    s=common()+theme(65,145,('T 让数字机制可理解',),66)+rect(65,205,360,365,HERO)+rect(88,238,314,290,'#edf2e8')
    s+=note(110,290,['H 真实产品界面','关键操作 / 状态','保留实际内容'],30)+line(445,390,645,390,ACC,5)
    s+=photo(685,205,450,180,'E2 线下触点 / 使用情境')+photo(685,405,450,95,'E1 真实操作记录')+metric(685,520,w=245)+note(950,555,['数据范围','与后台对应'],22)
    add('U01','数字产品与界面','APP / 小程序 / 互动屏 / 线上服务','界面机制连接真实使用和结果',s)
    return data


def svg(body,w=1200,h=675):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g font-family="Arial, sans-serif">{body}</g></svg>'


def overview(cards,columns=3):
    tilew=440; scale=tilew/1200; gap=30; margin=35; cellh=310
    rows=(len(cards)+columns-1)//columns; w=margin*2+columns*tilew+(columns-1)*gap; h=130+rows*cellh
    body=rect(0,0,w,h,'#e8ece5')+text(margin,49,'CASEBOARD · 主视觉—主题—数据—证据',29)+text(margin,84,'原创占位参考；选择素材类型与证明关系，再创造本案版式',21)
    for n,c in enumerate(cards):
        x=margin+(n%columns)*(tilew+gap);y=115+(n//columns)*cellh
        body+=f'<g transform="translate({x} {y}) scale({scale})">{c["svg"]}</g>'
        body+=text(x,y+275,c['id']+'  '+c['title'],23,INK,700)
        body+=text(x,y+301,c['condition'],17)
    return svg(body,w,h)


def main():
    DEST.mkdir(parents=True,exist_ok=True)
    cards=layouts()
    for c in cards:(DEST/c['file']).write_text(svg(c['svg']),encoding='utf-8')
    (DEST/'overview.svg').write_text(overview(cards),encoding='utf-8')
    (DEST/'selected-preview.svg').write_text(overview([c for c in cards if c['id'] in ('P01','O02','S01','D01')],2),encoding='utf-8')
    catalog=[{k:v for k,v in c.items() if k!='svg'} for c in cards]
    (DEST/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    rows=['# 十四类主体参考目录','',
          '十四张参考卡都是独立重绘的 16:9 结构表达，不包含商业参考原图、原品牌字形、原数据或原装饰。占位不是最终设计，也不是项目证据。先按素材类型选卡，再按主题与数据关系重新设计。','',
          '这 14 类是素材主体分类，并不是全部构图。识别主体后，再到 [32 种构图机制](mechanism-library.md) 根据真实画面条件选择关系；不要每次看到同类素材就复用本页示意坐标。','',
          '| 编号 / 独立参考卡 | 主视觉素材 | 构图关系示意 |','|---|---|---|']
    for c in cards:rows.append(f'| [{c["id"]} {c["title"]}](../assets/layout-library/{c["file"]}) | {c["condition"]} | {c["mechanism"]} |')
    rows+=['','H = 真实主视觉；T = 主题与主张；M = 经核实的结果；E = 对应证据。H、E 可以是原始照片、截图或图表，但证明能力依材料决定。数据块不能仅有巨大的数字，必须保留单位与必要范围。','',
           '选型时同时查阅 SKILL.md 所指向的素材分类与证据规范。一个案例可以属于多个主体类型，只选一个主导机制；相同类型可以产生不同版式。无需为了填满占位卡而编造数据、补拍照或要求不必要素材。']
    (ROOT/'skills/caseboard-ppt/references/layout-library.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
    print(f'Generated {len(cards)} 16:9 placeholder diagrams, overviews and catalog.')


if __name__=='__main__':main()
