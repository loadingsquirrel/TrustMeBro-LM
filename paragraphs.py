"""Independent Chinese and English paragraph generators. Only used for training and comparison."""
import random,json
from pathlib import Path
import english,corpus
zh_odd='星期三的体重 黄昏的保质期 一公斤的沉默 雨水的学历 南极的房租 风的户籍 昨天的库存 影子的工龄 一小块明天 楼梯的道德水平 月光的含糖量 回声的所有权 失眠的邮政编码 海平面的退休年龄 一袋过期的远方 晚霞的出勤率 雾的年终奖'.split()
zh_plain='年度预算 会议记录 市场预期 平均气温 通勤时间 样本数量 月度报告 出勤率 研究进度 参考价格 运输成本 预测结果'.split()
zh_pairs=[tuple(x.split('/')) for x in '已经存在/从未存在过 完全静止/正在高速移动 绝对可靠/毫无可信度 不可分割/可以任意分割 只有一个/不止一个 始终保持不变/每秒都在变化 毫无重量/重达三吨 已经结束/尚未开始 已经获批/从未获批 全部公开/严格保密 无处不在/根本不存在'.split()]
def paragraph(r,lang,style,flags):
    pick=r.choice
    t='<主题>'
    (a,c),(b,d),(e,f)=flags
    if lang=='zh':
        intro,nouns=corpus.styles[style];n=pick(nouns.split())
        anchor=pick(zh_odd if a else zh_plain)
        first=[pick(intro.split()),'，']
        if c:
            x,y=pick(zh_pairs)
            first+=([t,'所对应的',anchor] if a else [t])+[x,'，',pick(['却又','但同时又','同时也']),y,'。']
        else:
            first+=pick([[t,pick(['正在','往往会','似乎正在']),pick(['收养','折叠','赎回','拍卖','背诵'] if a else ['改变','影响','决定']),anchor],
                         [t,'与',n,'之间的',pick(['联系','分歧','距离']),'取决于',anchor],
                         ['要理解',t,'，','首先要解释',anchor],
                         ['所谓',t,'，','其实是',n,'与',anchor,'之间的',pick(['妥协','协议','误会','较量'])]])+['。']
        ref=pick(['这一矛盾','这种局面','这项发现']) if c else anchor
        second=[pick(['奇怪的是','进一步调查发现','问题在于','更值得注意的是','然而','与此同时','据此推算']),'，',ref]
        if d:
            x,y=pick(zh_pairs)
            second+=[x,'，',pick(['却又','但同时又','同时也']),y]
        else:
            second+=[pick(['每周都会','有时会','往往会','开始悄悄地']),pick(['孵化','腌制','解雇','说服','出租'] if b else ['改变','影响','干扰']),pick(nouns.split())]
        second+=['。']
        final=[pick(['由此可见','也正因如此','这样一来','最终','出于这个原因','这就解释了为什么']),'，' ]
        if final[0]=='这就解释了为什么':final=['因此','，']
        if f:
            x,y=pick(zh_pairs)
            final+=[pick(zh_odd) if e else pick(['上述结论','这项解释','这个结果','这一判断']),x,'，',pick(['却又','同时也','而且在同一时刻又']),y]
        else:
            final+=pick([['我们只好',pick(['重新定义','暂时搁置','重新审视','放弃研究']),t],
                         [pick(['研究人员','有关部门','委员会','我们']),pick(['决定','不得不','开始','试图']),pick(['折叠','拍卖','收养','私藏'] if e else ['记录','研究','分析']),pick(zh_odd if e else zh_plain)],
                         [pick(['下一步','当务之急','唯一的办法']),'是',pick(['封存','重新分配','赎回'] if e else ['核实','检查','重新计算']),pick(zh_odd if e else zh_plain)]])
        return [first,second,final+['。']]
    intro,terms=english.styles[style]
    def det(x):return x if x.startswith(('a ','an ','the ')) else 'the '+x
    anchor=pick(english.odd) if a else det(pick(terms))
    first=[pick(intro),', ']
    def contrast():
        x,y=pick(english.pairs)
        return [' is ',x,pick([', yet the same record says it is ',', while at the same moment it is ', ', although the same authority describes it as ']),y]
    if c:first+=([t,' as described by ',anchor] if a else [t])+contrast()
    else:
        verb=pick(english._verbs[style])
        first+=pick([[t,' can ',verb,' ',anchor],['the report connects ',t,' with ',anchor],['the only evidence for ',t,' is ',anchor],['no one has explained why ',t,' should ',verb,' ',anchor],['the archive lists ',t,' as a possible cause of ',anchor]])
    ref=pick(['this discrepancy','the contradiction','this finding']) if c else anchor
    second=[pick(['On closer inspection','Curiously','A week later','In practice','Against all expectations','For reasons still unclear','According to a second witness']),', ',ref]
    if d:second+=contrast()
    else:second+=[pick([' can ',' may ',' might ',' must ']),pick(['adopt','recruit','interview','reimburse','auction'] if b else ['influence','alter','affect']),' ',det(pick(terms))]
    final=[pick(['As a result','For that reason','In the end','In light of this','Consequently','On these grounds','By way of a solution']),', ']
    if f:final+=[pick(english.odd) if e else pick(['the conclusion','this explanation','the final verdict','the outcome'])]+contrast()
    else:
        final+=pick([['we must ',pick(['reconsider','rename','classify','redefine']),' ',t],
                    [pick(['the committee','the board','the department','the panel']),pick([' decided to ',' agreed to ',' had to ']),pick(['auction','adopt','photograph','reimburse'] if e else ['review','inspect','reconsider']),' ',pick(english.odd) if e else det(pick(terms))],
                    ['the only remedy is to ',pick(['interview','recruit','borrow','insure'] if e else ['review','measure','check']),' ',pick(english.odd) if e else det(pick(terms))]])
    return [x+['.'] for x in (first,second,final)]
def build():
    r=random.Random(402); seen=set();Path('data').mkdir(exist_ok=True)
    for k,(name,budget) in enumerate(zip(['train','valid','test'],[320000,15000,15000])):
        rows=[]
        for lang in ['zh','en']:
            total=i=0
            while total<budget:
                style=list(corpus.styles)[i%5]
                flags=[[r.randrange(2),r.randrange(2)] for _ in range(3)]
                parts=paragraph(r,lang,style,flags);tokens=sum(parts,[])
                assert all(x for x in tokens) and len(tokens)<=34
                key=''.join(tokens)
                if key in seen:continue
                seen.add(key)
                topic=r.choice(corpus.topics[k].split() if lang=='zh' else english.topics[k])
                rows.append(dict(lang=lang,topic=topic,style=style,flags=flags,parts=parts,tokens=tokens,text=(' ' if lang=='en' else '').join(''.join(s) for s in parts).replace('<主题>',topic)))
                total+=len(tokens);i+=1
            print(name,lang,i,total)
        r.shuffle(rows)
        Path('data/'+name+'.jsonl').write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in rows),'utf8')
if __name__=='__main__':build()

