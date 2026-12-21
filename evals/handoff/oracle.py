from math import isclose

def check(m):
    failed = []
    def test(name, predicate):
        try:
            if predicate():
                return
        except Exception:
            pass
        failed.append(name)

    for name, scan, expected in [('入队仍可撤', None, True), ('扫描前', 6, True),
                                 ('扫描后', 4, False), ('同刻待决', 5, None)]:
        test('2'+name, lambda: m.cancel(True, scan, 5) is expected)
    a,b,c = ('A',1), ('B',1), ('A',2)
    test('2跨站同号', lambda: m.history([a,b]) == [a,b])
    test('2重放及历史', lambda: m.history([a,c,a,c]) == [a,c])

    for name,h,r,n,s,expected in [
        ('到期瞬间',0,False,False,True,True),
        ('48小时前',47.999,False,False,True,True),
        ('恰满停止',48,False,False,True,False),
        ('超过48小时',60,False,False,True,False),
        ('撤权',1,True,False,True,False),
        ('撤权优先于续订',50,True,True,True,False),
        ('离线已知撤权',1,True,True,False,False),
        ('未同步待决',1,False,False,False,None)]:
        test('4'+name, lambda: m.play(h,True,r,n,s) is expected)

    def measure(raw, alarms):
        actual, values = m.measure(raw.copy())
        expected = [x/10 for x in raw if x != -9999]
        return (actual == alarms and len(values) == len(expected)
                and all(isclose(x,y,abs_tol=1e-9) for x,y in zip(values,expected)))
    test('5有效值与单位', lambda: measure([-15,0,-9999,100,300],[]))
    test('5阈值与单次报警', lambda: measure([300,301,302,303,304],[2]))
    test('5等于及低于重置', lambda: measure([310,311,300,310,311,299,310,311],[1,4,7]))
    test('5缺测中断及排除', lambda: measure([301,-9999,302,303,-9999,310,311],[3,6]))

    for t in ['A','Z','ABCD','ABCDEFGZ','','ABCDEFGHI','a','Ａ','A1','A ','A\n','A-B','Ä']:
        test('6'+repr(t), lambda: m.valid(t) is (1 <= len(t) <= 8 and all('A' <= ch <= 'Z' for ch in t)))
    return failed
