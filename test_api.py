"""完整API测试脚本"""
import requests
import time
import json

BASE = 'http://localhost:5000/api'
session = requests.Session()

def test(name, resp):
    try:
        data = resp.json()
    except:
        print(f"\u2717 {name}: HTTP {resp.status_code}, body={resp.text[:100]}")
        return {'success': False}
    ok = data.get('success', False)
    mark = '\u2713' if ok else '\u2717'
    print(f"{mark} {name}: {json.dumps(data, ensure_ascii=False)[:120]}")
    return data

# 1. 管理员登录
print("=" * 60)
print("管理员功能测试")
print("=" * 60)
admin_session = requests.Session()
test("管理员登录", admin_session.post(f'{BASE}/auth/login', json={'username':'admin','password':'admin123'}))
test("获取统计", admin_session.get(f'{BASE}/admin/stats'))
test("获取配置", admin_session.get(f'{BASE}/admin/configs'))

# 2. 先创建被试账号
test("批量创建被试", admin_session.post(f'{BASE}/admin/subjects/batch-create', json={'prefix':'subject','startNum':1,'count':5,'defaultPassword':'123456'}))

print("\n" + "=" * 60)
print("被试实验流程测试")
print("=" * 60)

test("被试登录", session.post(f'{BASE}/auth/login', json={'username':'subject0006','password':'123456'}))
test("首次登录", session.post(f'{BASE}/auth/first-login', json={'newPassword':'test1234','realName':'李四'}))
d = test("获取进度", session.get(f'{BASE}/experiment/progress'))
test("同意知情", session.post(f'{BASE}/experiment/consent'))
test("进入exp1_test", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp1_test'}))
test("进入exp1_running", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp1_running'}))

# 提交实验1全部10题
print("\n--- 实验1答案提交 ---")
d = test("获取exp1题目", session.get(f'{BASE}/experiment/exp1/questions'))
now = int(time.time() * 1000)
for i in range(1, 11):
    choice = 'A' if i % 2 == 0 else 'B'
    test(f"  提交Q{i}", session.post(f'{BASE}/experiment/exp1/submit', json={
        'questionId': i, 'choice': choice,
        'qStartTime': now + i*2000, 'qEndTime': now + i*2000 + 1500,
        'decisionTimeMs': 1500
    }))

test("进入exp1_result", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp1_result'}))
test("获取exp1结果", session.get(f'{BASE}/experiment/exp1/result'))

# 实验2
print("\n--- 实验2答案提交 ---")
test("进入exp2_intro", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp2_intro'}))
test("进入exp2_test", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp2_test'}))
test("进入exp2_running", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp2_running'}))

d = test("获取exp2题目", session.get(f'{BASE}/experiment/exp2/questions'))
questions = d.get('questions', [])
for q in questions:
    domain = q.get('domain', 'gain')
    test(f"  提交Q{q['id']}", session.post(f'{BASE}/experiment/exp2/submit', json={
        'questionId': q['id'], 'domain': domain, 'choice': 'A',
        'qStartTime': now + q['id']*2000, 'qEndTime': now + q['id']*2000 + 1800,
        'decisionTimeMs': 1800
    }))

test("进入exp2_result", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp2_result'}))
test("获取exp2结果", session.get(f'{BASE}/experiment/exp2/result'))

# 实验3
print("\n--- 实验3轮次提交 ---")
test("进入exp3_intro", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp3_intro'}))
test("进入exp3_test", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp3_test'}))
test("进入exp3_running", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp3_running'}))

d = test("获取exp3配置", session.get(f'{BASE}/experiment/exp3/config'))

for r in range(1, 7):
    test(f"  提交R{r}", session.post(f'{BASE}/experiment/exp3/submit-round', json={
        'roundId': r, 'isParticipate': True, 'purchaseMode': 'fixed',
        'purchaseQuantity': 50,
        'qStartTime': now + r*3000, 'qEndTime': now + r*3000 + 2000,
        'decisionTimeMs': 2000
    }))

test("认真检测", session.post(f'{BASE}/experiment/exp3/attention-check', json={
    'inputValue': 100, 'decisionTimeMs': 3000
}))

test("进入exp3_result", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'exp3_result'}))
test("进入completed", session.post(f'{BASE}/experiment/advance-stage', json={'targetStage':'completed'}))

# 最终结果
print("\n--- 最终结果 ---")
test("最终结果", session.get(f'{BASE}/experiment/final-result'))

# 数据导出
print("\n--- 数据导出 ---")
resp = admin_session.get(f'{BASE}/export/excel')
if resp.status_code == 200 and resp.headers.get('content-type', '').startswith('application/'):
    print(f"✓ Excel导出成功, 大小: {len(resp.content)} bytes")
else:
    print(f"✗ Excel导出失败: {resp.status_code} {resp.text[:100]}")

print("\n" + "=" * 60)
print("测试完成!")
print("=" * 60)
