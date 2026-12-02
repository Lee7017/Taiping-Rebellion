"""Convert the original TSV-derived dataset, retaining all original IDs and prose."""
import copy

def upgrade(data, add_summaries=False):
    if data['schemaVersion']==1:
        for e in data['events']:
            date=e.pop('date'); precision=e.pop('datePrecision'); parts=list(map(int,date.split('-')))
            point=dict(zip(('year','month','day'),parts),precision=precision)
            e['time']={'type':'instant','calendar':'gregorian','certainty':'certain','originalText':date,'conversionBasis':'','start':point,'end':None}
        data['schemaVersion']=2
    if add_summaries:
        byid={e['id']:e for e in data['events']}
        for id,a,b,title,text in [
            ('D001','E021','E049','北伐 · 全程','北伐自1853年5月展开，至1855年5月结束；中间各阶段请查看同一脉络的月度纪事。'),
            ('D002','E028','E046','上海小刀会起义 · 全程','上海县城自1853年9月由小刀会控制，至1855年2月清军重新控制县城。'),
            ('D003','E061','E093','第二次鸦片战争 · 全程','从1856年10月亚罗号争端至1860年10月英法《北京条约》，其间经历交涉、战事与条约签订。')]:
            if id in byid:continue
            x,y=byid[a],byid[b];e=copy.deepcopy(x);e.update(id=id,title=title,event=text,after=y['after'],sources=list(dict.fromkeys(x['sources']+y['sources'])),verification='根据 V1 起止事件汇总，待逐条校勘',notes=f'关联 {a} / {b}；地图固定标记起点地点，不代表整个期间的实际活动范围。',relatedEventIds=[a,b]);e['time'].update(type='duration',originalText=x['time']['originalText']+' 至 '+y['time']['originalText'],end=copy.deepcopy(y['time']['start']));data['events'].append(e)
    return data

if __name__=='__main__':
    import json
    from pathlib import Path
    p=Path(__file__).parent/'events.json'
    p.write_text(json.dumps(upgrade(json.loads(p.read_text()),True),ensure_ascii=False,indent=2)+'\n')
