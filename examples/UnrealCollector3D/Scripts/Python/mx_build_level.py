"""Construit le niveau de « UnrealCollector3D » dans l'éditeur Unreal.

Généré par MxSystem Game Creator AI.
À lancer dans Unreal : Tools -> Execute Python Script… (ou la console Python),
ou via le pont HTTP MxSystem (Remote Control).
"""
import unreal

# --- Helpers compatibles multi-versions d'Unreal ---------------------------

def _actor_subsystem():
    try:
        return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    except Exception:
        return None


def spawn(cls, x, y, z):
    loc = unreal.Vector(x, y, z)
    rot = unreal.Rotator(0.0, 0.0, 0.0)
    sub = _actor_subsystem()
    if sub:
        return sub.spawn_actor_from_class(cls, loc, rot)
    return unreal.EditorLevelLibrary.spawn_actor_from_class(cls, loc, rot)


def load_mesh(path):
    return unreal.EditorAssetLibrary.load_asset(path)


def save_level():
    try:
        sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        sub.save_current_level()
    except Exception:
        try:
            unreal.EditorLevelLibrary.save_current_level()
        except Exception as exc:
            unreal.log_warning("Sauvegarde manuelle requise : %s" % exc)


def build():
    unreal.log("MxSystem : construction du niveau « UnrealCollector3D »…")

    # Sol
    cube = load_mesh("/Engine/BasicShapes/Cube.Cube")
    floor = spawn(unreal.StaticMeshActor, 0, 0, -50)
    floor.static_mesh_component.set_static_mesh(cube)
    floor.set_actor_scale3d(unreal.Vector(40.0, 40.0, 1.0))
    floor.set_actor_label("Floor")

    # Point d'apparition du joueur
    start = spawn(unreal.PlayerStart, 0, 0, 120)
    start.set_actor_label("PlayerStart")

    # Pièces à ramasser
    cyl = load_mesh("/Engine/BasicShapes/Cylinder.Cylinder")
    coin = spawn(unreal.StaticMeshActor, 400, 400, 100)
    coin.static_mesh_component.set_static_mesh(cyl)
    coin.set_actor_scale3d(unreal.Vector(0.8, 0.8, 0.1))
    coin.set_actor_label('Coin_1')
    coin = spawn(unreal.StaticMeshActor, -400, 400, 100)
    coin.static_mesh_component.set_static_mesh(cyl)
    coin.set_actor_scale3d(unreal.Vector(0.8, 0.8, 0.1))
    coin.set_actor_label('Coin_2')
    coin = spawn(unreal.StaticMeshActor, 400, -400, 100)
    coin.static_mesh_component.set_static_mesh(cyl)
    coin.set_actor_scale3d(unreal.Vector(0.8, 0.8, 0.1))
    coin.set_actor_label('Coin_3')
    coin = spawn(unreal.StaticMeshActor, -400, -400, 100)
    coin.static_mesh_component.set_static_mesh(cyl)
    coin.set_actor_scale3d(unreal.Vector(0.8, 0.8, 0.1))
    coin.set_actor_label('Coin_4')
    coin = spawn(unreal.StaticMeshActor, 0, 0, 100)
    coin.static_mesh_component.set_static_mesh(cyl)
    coin.set_actor_scale3d(unreal.Vector(0.8, 0.8, 0.1))
    coin.set_actor_label('Coin_5')

    save_level()
    unreal.log("MxSystem : niveau construit et sauvegardé.")


build()
