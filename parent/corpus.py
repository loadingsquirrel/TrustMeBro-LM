"""独立模板基线和合成语料。部署时无需此文件。"""
import random,json
from pathlib import Path
styles={
'学术':('本文认为 据匿名评审透露 综述指出 根据附录中的记录 在控制了季节因素之后 就现有文献而言 研究小组发现 初步统计表明','样本 参考文献 脚注 研究假设 调查问卷 摘要 学术争议'),
'哲学':('从存在的角度看 沉思之后我们发现 若暂时搁置常识 按照怀疑论的说法 在意识深处 就自由意志而言 从本体论出发 换一个角度看','自我 绝对真理 怀疑 存在 虚无 意识 自由意志'),
'经济':('据季度财报披露 按不变价格计算 在市场开盘之前 从供需关系看 分析师认为 考虑到边际成本 据交易所公告 在本轮复苏中','通胀率 现金流 折旧费 期货市场 家庭预算 消费信心 购买力'),
'科学':('实验记录显示 在标准气压下 经反复测量 显微镜下的证据表明 根据观测日志 在接近绝对零度时 对照实验发现 仪器读数表明','引力 光速 磁场 背景噪声 电子 温度计 相对湿度'),
'纯荒诞':('据一只知情的袜子透露 在星期八的清晨 经全体影子表决 按照雨伞的遗嘱 在冰箱的主持下 据走廊尽头的传闻 趁地平线不注意 在月亮下班以后','拖鞋 折叠椅 隔夜的梦 一声喷嚏 玻璃的乡愁 北风的简历 沉默的土豆')}
topics=['雨伞 地铁 咖啡 时间 论文 股票 光线 影子 月亮 闹钟 假期 椅子 海水 森林 书店 面包 自行车 记忆 牙刷 邮票 春天 闪电 音乐 云朵 窗户 家务 人生 火车 图书馆 周末','峡谷 口琴 候鸟 水杯','量子奶茶 红绿灯的退休金 海底邮局 无重力菜市场 失眠的长颈鹿']
def sample(r,style,a,c):
    pick=lambda s:r.choice(s.split())
    intro,terms=styles[style]
    lead=[pick(intro if r.random()<.78 else '由此可见 与此同时 进一步说 话虽如此 也正因如此 值得一提的是 反过来看 问题在于 归根结底 换言之 从这个意义上说'),'，']
    t='<主题>'
    n=pick(terms)
    obj=pick('误差 成本 进度 顺序 周期 范围 记录 变化 趋势') if not a else pick('星期三的体重 黄昏的保质期 一公斤的沉默 雨水的学历 南极的房租 风的户籍 昨天的库存 影子的工龄 一小块明天 楼梯的道德水平 月光的含糖量 回声的所有权 失眠的邮政编码 海平面的退休年龄')
    verb=pick('影响 改变 决定 限制 干扰 反映') if not a else pick('收养 腌制 赎回 说服 折叠 出租 孵化 解雇 蒸发掉 私藏 拍卖 背诵')
    adv=pick('正在 似乎正在 一直在 尝试 每周都会 有时会 往往会 开始悄悄地')
    if c:
        x,y=r.choice([('已经存在','从未存在过'),('完全静止','正在高速移动'),('绝对可靠','毫无可信度'),('不可分割','可以任意分割'),('只有一个','不止一个'),('始终保持不变','每秒都在变化'),('毫无重量','重达三吨'),('已经结束','尚未开始')])
        subj=r.choice([[t],[t,'所引发的',n],['与',t,'有关的',obj],[t,'所对应的',obj]]) if a else r.choice([[t],[t,'的',pick('规模 成本 增幅 影响 价值 历史 产量 价格 总量 用途 来源 结论')]])
        return lead+subj+[x,'，',pick('但同时又 却又 同时也 而且在同一时刻又'),y,'。']
    parts=r.choice([
        [t,adv,verb,obj],
        ['在',t,'的影响下','，',n,adv,verb,obj],
        ['只要',t,verb,'了',obj,'，',n,'就会',pick('消失 翻倍 涌现 失去意义 停止变化')],
        ['由于',obj,pick('不断增加 无法确定 突然消失 被高估了'),'，',t,'只好',verb,n],
        ['每当',t,pick('出现 消失 发生变化 被提及'),'，',n,'就会',verb,obj],
        ['为了',verb,obj,'，',n,pick('不得不 开始 决定 试图'),'重新定义',t],
        ['如果没有',t,'，',n,'就无法',verb,obj],
        [t,'之所以',pick('备受关注 无处不在 难以解释 如此昂贵'),'，','是因为',n,adv,verb,obj],
        [t,'的',pick('未来 走向 命运 价值'),'在很大程度上取决于',obj],
        ['所谓',t,'，','其实是',n,'与',obj,'之间的',pick('妥协 协议 误会 平衡 较量')],
        [t,'与',n,'之间的',pick('联系 分歧 距离 差异'),'取决于',obj]
    ])
    return lead+parts+['。']
def build():
    import english
    r=random.Random(401); seen=set(); Path('data').mkdir(exist_ok=True)
    for k,(name,budget) in enumerate(zip(['train','valid','test'],[300000,16000,16000])):
        records=[]
        for lang,fn,pool in [('zh',sample,topics[k].split()),('en',english.sample,english.topics[k])]:
            i=n=0
            while n<budget:
                style=list(styles)[i%5]; a=i//5%2;c=i//10%2
                for attempt in range(10000):
                    s=[t for t in fn(r,style,a,c) if t]
                    assert s.count("." if lang=="en" else "。")==1 and len(s)<=15
                    if ''.join(s) not in seen: break
                else:raise RuntimeError('exhausted')
                seen.add(''.join(s));topic=r.choice(pool)
                records.append(dict(lang=lang,style=style,a=a,c=c,topic=topic,tokens=s,text=''.join(s).replace('<主题>',topic)))
                i+=1;n+=len(s)
            print(name,lang,i,n)
        r.shuffle(records)
        with open('data/'+name+'.jsonl','w',encoding='utf8') as f:
            for x in records:print(json.dumps(x,ensure_ascii=False),file=f)
if __name__=='__main__':build()



