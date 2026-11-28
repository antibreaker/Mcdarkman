# 북스탠드 L자 부품 - 좌우 반전(미러) 버전 생성 스크립트  (v2: 측면 사진 반영)
# 사용법: Blender > Scripting 탭 > 이 파일 열기 > Run Script (Alt+P)
# 치수는 사진(자 눈금)으로 추정한 값입니다. 캘리퍼스로 원본을 재서 아래 값을 고친 뒤 다시 실행하세요.
#
# 좌표: 부품을 평평한 뒷면(Z=0)이 바닥에 닿게 눕힘. 다리 = -Y 방향, 팔 = +X 방향(반전 전).
#       돔 손잡이와 C클립 입구는 +Z(앞면) 쪽.
import bpy, math, os

# ===== 치수 (단위: mm) =====
LEG_LEN   = 69.0   # 팔 중심선 ~ 다리 맨 아래 끝
ARM_LEN   = 33.0   # 다리 중심선 ~ 돔 손잡이 중심
ARM_ANGLE = 90.0   # 다리-팔 사이 각도 (사진상 90~92°)
BAR_W     = 5.0    # 막대 폭 (평면 방향, 실측)
BAR_T     = 5.0    # 막대 두께 (Z, 실측)
BEND_R    = 1.5    # 꺾인 곳 안쪽 반지름 (바깥 반지름 = BEND_R + BAR_W)

KNOB_D    = 8.5    # 돔 손잡이 지름
KNOB_H    = 7.5    # 돔 손잡이 전체 높이 (뒷면부터 꼭대기까지)
DIMPLE_D  = 2.5    # 돔 꼭대기 홈 지름 (0이면 없음)
DIMPLE_H  = 1.2    # 돔 꼭대기 홈 깊이

CLIP_OD   = 7.0    # C클립 바깥지름
CLIP_ID   = 3.5    # C클립 안지름 (실측 반지름 1.75mm)
CLIP_LEN  = 7.5    # C클립 길이 (팔 방향, X)
CLIP_GAP  = 2.8    # C클립 입구 폭 (핀보다 약간 작아야 '딸깍' 끼워짐)

MIRROR    = True   # True = 사진 부품의 좌우 반전 버전
EXPORT    = True   # STL 자동 저장 (.blend 파일 옆, 없으면 홈 폴더)
SEG       = 96

def sel_only(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active = o

def box(x0, x1, y0, y1, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
    o = bpy.context.active_object; o.scale = (x1-x0, y1-y0, z1-z0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o

def cyl(r, h, loc, axis='Z'):
    rot = {'Z': (0, 0, 0), 'X': (0, math.pi/2, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=SEG, radius=r, depth=h, location=loc, rotation=rot)
    return bpy.context.active_object

def sphere(r, loc):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=SEG, ring_count=SEG//2, radius=r, location=loc)
    return bpy.context.active_object

def boolean(t, c, op):
    m = t.modifiers.new("b", 'BOOLEAN'); m.operation = op; m.object = c; m.solver = 'EXACT'
    sel_only(t); bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(c, do_unlink=True)

for o in [o for o in bpy.data.objects if o.name.startswith("BookStandPart")]:
    bpy.data.objects.remove(o, do_unlink=True)

W, T, rf = BAR_W, BAR_T, BEND_R
Ro = rf + W
cx, cy = W/2 + rf, -W/2 - rf                      # 꺾임 중심
a = math.radians(ARM_ANGLE - 90.0)
kx, ky = ARM_LEN*math.cos(a), ARM_LEN*math.sin(a)  # 손잡이 중심
cr = CLIP_OD/2
clip_y, clip_z = -LEG_LEN + cr, cr                 # C클립 중심 (뒷면에 닿게)

# 다리 (꺾임 시작 ~ C클립 중심)
part = box(-W/2, W/2, clip_y, cy, 0, T); part.name = "BookStandPart"
# 팔 (꺾임 끝 ~ 손잡이), 각도 적용
arm = box(0, ARM_LEN - cx, -W/2, W/2, 0, T)
arm.location = (cx*math.cos(a), cx*math.sin(a), 0); arm.rotation_euler = (0, 0, a)
sel_only(arm); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
boolean(part, arm, 'UNION')
# 둥근 꺾임 (1/4 도넛)
bend = box(-W/2, cx, cy, W/2, 0, T)
boolean(bend, cyl(Ro, T + 2, (cx, cy, T/2)), 'INTERSECT')
boolean(bend, cyl(rf, T + 2, (cx, cy, T/2)), 'DIFFERENCE')
boolean(part, bend, 'UNION')
# 돔 손잡이 = 원기둥 + 반구
kr = KNOB_D/2; zc = KNOB_H - kr
boolean(part, cyl(kr, zc, (kx, ky, zc/2)), 'UNION')
dome = sphere(kr, (kx, ky, zc)); boolean(dome, box(kx-kr-1, kx+kr+1, ky-kr-1, ky+kr+1, zc, zc+kr+1), 'INTERSECT')
boolean(part, dome, 'UNION')
if DIMPLE_D > 0:
    boolean(part, cyl(DIMPLE_D/2, DIMPLE_H*2, (kx, ky, KNOB_H)), 'DIFFERENCE')
# C클립 (축 = X), 입구는 +Z
boolean(part, cyl(cr, CLIP_LEN, (0, clip_y, clip_z), 'X'), 'UNION')
boolean(part, cyl(CLIP_ID/2, CLIP_LEN + 2, (0, clip_y, clip_z), 'X'), 'DIFFERENCE')
boolean(part, box(-CLIP_LEN, CLIP_LEN, clip_y - CLIP_GAP/2, clip_y + CLIP_GAP/2, clip_z, CLIP_OD + 2), 'DIFFERENCE')

if MIRROR:
    sel_only(part); part.scale.x = -1
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')

if EXPORT:
    folder = os.path.dirname(bpy.data.filepath) or os.path.expanduser("~")
    path = os.path.join(folder, "book_stand_part_mirrored.stl")
    sel_only(part)
    if hasattr(bpy.ops.wm, "stl_export"):
        bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0)
    else:
        bpy.ops.export_mesh.stl(filepath=path, use_selection=True, global_scale=1.0)
    print("STL 저장:", path)
