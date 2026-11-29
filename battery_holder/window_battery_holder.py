# 창문걸이 배터리박스 홀더 (크리스마스 조명용, 3xAA 배터리박스)
# 사용법: Blender > Scripting 탭 > 이 파일 열기 > Run Script (Alt+P)  -> STL 자동 저장
#
# 구조: 배터리박스를 옆으로 밀어 넣는 슬리브 + 위쪽 얇은 '혀(tongue)'를
#       창틀과 창문 사이 틈에 끼우고 창문을 닫으면 고정됨. 앞면 아래 고리에 별 장식 끈을 걸 수 있음.
# 좌표: X = 가로(박스 긴 방향), Y = 창문에서 바깥쪽(뒷면 Y=0), Z = 위쪽
import bpy, os

# ===== 배터리박스 실측값 (mm) - 꼭 재서 넣으세요 =====
BOX_L   = 68.0   # 배터리박스 길이 (가로)
BOX_H   = 49.0   # 배터리박스 높이 (세로로 세웠을 때)
BOX_T   = 20.0   # 배터리박스 두께
FIT     = 1.0    # 여유 (각 방향 합계)

# ===== 홀더 =====
WALL      = 2.0   # 벽 두께
FRAME     = 6.0   # 앞면 창(구멍) 테두리 폭 (스위치 조작용 구멍)
TONGUE_T  = 1.0   # 혀 두께 = 창문 틈 두께 (창문 닫혔을 때 끼울 수 있게 1.0~1.5)
TONGUE_W  = 40.0  # 혀 폭
TONGUE_H  = 25.0  # 혀 길이 (틈에 들어가는 깊이)
WIRE_W    = 4.0   # 왼쪽 막힌 면의 전선 홈 폭
HOOK      = True  # 앞면 고리 (장식 끈 걸이)
EXPORT    = True

def sel_only(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active = o

def box(x0, x1, y0, y1, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
    o = bpy.context.active_object; o.scale = (x1-x0, y1-y0, z1-z0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o

def boolean(t, c, op):
    m = t.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = c; m.solver = 'EXACT'
    sel_only(t); bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(c, do_unlink=True)

for o in [o for o in bpy.data.objects if o.name.startswith("BatteryHolder")]:
    bpy.data.objects.remove(o, do_unlink=True)

iL, iH, iT = BOX_L + FIT, BOX_H + FIT, BOX_T + FIT
L, H, D = iL + WALL, iH + 2*WALL, iT + 2*WALL     # 오른쪽 끝은 열림, 왼쪽은 막힘

part = box(0, L, 0, D, 0, H); part.name = "BatteryHolder"
boolean(part, box(WALL, L + 1, WALL, WALL + iT, WALL, WALL + iH), 'DIFFERENCE')            # 내부 공간
boolean(part, box(WALL + FRAME, L - FRAME, D - WALL - 1, D + 1, WALL + FRAME, H - FRAME), 'DIFFERENCE')  # 앞면 창
boolean(part, box(-1, WALL + 1, WALL + iT/2 - WIRE_W/2, WALL + iT/2 + WIRE_W/2, -1, WALL + 8), 'DIFFERENCE')  # 전선 홈
# 혀: 뒷면과 같은 평면, 위로 뻗음 (뿌리 부분은 두껍게 보강)
boolean(part, box(L/2 - TONGUE_W/2, L/2 + TONGUE_W/2, 0, TONGUE_T, H - 1, H + TONGUE_H), 'UNION')
boolean(part, box(L/2 - TONGUE_W/2, L/2 + TONGUE_W/2, 0, WALL, H - 1, H + 3), 'UNION')
if HOOK:  # 앞면 오른쪽 아래, 바깥으로 나왔다 위로 꺾인 고리
    hx = L - FRAME - 8
    boolean(part, box(hx, hx + 4, D - 1, D + 7, 0.5, 3.5), 'UNION')
    boolean(part, box(hx, hx + 4, D + 5, D + 7, 0.5, 9.0), 'UNION')

if EXPORT:
    folder = os.path.dirname(bpy.data.filepath) or os.path.expanduser("~")
    path = os.path.join(folder, "window_battery_holder.stl")
    sel_only(part)
    if hasattr(bpy.ops.wm, "stl_export"):
        bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0)
    else:
        bpy.ops.export_mesh.stl(filepath=path, use_selection=True, global_scale=1.0)
    print("STL 저장:", path)
