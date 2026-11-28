# 북스탠드 L자 부품 - 좌우 반전(미러) 버전 생성 스크립트
# 사용법: Blender > Scripting 탭 > 이 파일 열기 > Run Script (Alt+P)
# 치수는 사진(자 눈금)으로 추정한 값이므로, 캘리퍼스로 원본(반대쪽 부품)을 재서 아래 값을 고친 뒤 다시 실행하세요.
import bpy, math, os

# ===== 치수 (단위: mm) =====
LEG_LEN   = 68.0   # 긴 다리: 꺾이는 곳(팔 중심선) ~ 아래 끝
ARM_LEN   = 30.0   # 짧은 팔: 다리 중심선 ~ 링 중심
ARM_ANGLE = 90.0   # 다리와 팔 사이 각도 (도)
BAR_W     = 5.5    # 막대 폭
BAR_T     = 4.0    # 막대 두께 (Z, 바닥에 누운 방향)
RING_OD   = 8.0    # 끝 링 바깥지름
RING_H    = 5.0    # 링 높이
HOLE_D    = 2.6    # 링 구멍 지름 (핀 지름 + 0.2 정도 여유)
CLIP_W    = 8.0    # 아래 끝 블록 폭
CLIP_L    = 6.0    # 아래 끝 블록 길이
CLIP_T    = 5.0    # 아래 끝 블록 두께
GROOVE_W  = 0.8    # 끝 블록 홈 폭
GROOVE_D  = 0.6    # 끝 블록 홈 깊이
MIRROR    = True   # True = 사진 부품의 좌우 반전 버전
EXPORT    = True   # STL 자동 저장 (.blend 파일 옆, 없으면 홈 폴더)
SEG       = 96     # 원 분할 수

def box(sx, sy, sz, loc, rz=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rz))
    o = bpy.context.active_object
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o

def cyl(r, h, loc):
    bpy.ops.mesh.primitive_cylinder_add(vertices=SEG, radius=r, depth=h, location=loc)
    return bpy.context.active_object

def boolean(target, cutter, op):
    m = target.modifiers.new("b", 'BOOLEAN')
    m.operation = op
    m.object = cutter
    m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

# 이전 결과 삭제
for o in [o for o in bpy.data.objects if o.name.startswith("BookStandPart")]:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')

a = math.radians(ARM_ANGLE - 90.0)            # 0 = 팔이 +X 방향
ex, ey = ARM_LEN * math.cos(a), ARM_LEN * math.sin(a)

part = box(BAR_W, LEG_LEN, BAR_T, (0, -LEG_LEN / 2, BAR_T / 2))                 # 다리
part.name = "BookStandPart"
boolean(part, box(ARM_LEN, BAR_W, BAR_T, (ex / 2, ey / 2, BAR_T / 2), a), 'UNION')  # 팔
boolean(part, cyl(BAR_W / 2, BAR_T, (0, 0, BAR_T / 2)), 'UNION')                 # 둥근 모서리
boolean(part, cyl(RING_OD / 2, RING_H, (ex, ey, RING_H / 2)), 'UNION')           # 링
boolean(part, box(CLIP_W, CLIP_L, CLIP_T, (0, -LEG_LEN + CLIP_L / 2, CLIP_T / 2)), 'UNION')  # 끝 블록
for f in (1 / 3, 2 / 3):                                                         # 끝 블록 홈
    y = -LEG_LEN + CLIP_L * f
    boolean(part, box(CLIP_W + 2, GROOVE_W, GROOVE_D * 2, (0, y, CLIP_T)), 'DIFFERENCE')
boolean(part, cyl(HOLE_D / 2, RING_H + 2, (ex, ey, RING_H / 2)), 'DIFFERENCE')   # 링 구멍

if MIRROR:  # 좌우 반전 후 법선 재계산
    part.scale.x = -1
    bpy.context.view_layer.objects.active = part
    part.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')

if EXPORT:
    folder = os.path.dirname(bpy.data.filepath) or os.path.expanduser("~")
    path = os.path.join(folder, "book_stand_part_mirrored.stl")
    bpy.ops.object.select_all(action='DESELECT')
    part.select_set(True)
    if hasattr(bpy.ops.wm, "stl_export"):      # Blender 4.2+
        bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0)
    else:                                       # Blender 2.8 ~ 4.1
        bpy.ops.export_mesh.stl(filepath=path, use_selection=True, global_scale=1.0)
    print("STL 저장:", path)
