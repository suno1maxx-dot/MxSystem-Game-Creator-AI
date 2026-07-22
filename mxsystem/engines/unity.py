"""Générateur de projets Unity (2D et 3D).

Contrairement à Godot, les scènes Unity (`.unity`) sont un format YAML complexe
lié à des GUID. Pour rester fiable, MxSystem n'écrit PAS de scène binaire : il
génère des **scripts C# qui construisent le jeu au lancement** grâce à
`[RuntimeInitializeOnLoadMethod]`. Résultat : il suffit d'ouvrir le dossier dans
Unity Hub (ou de copier le dossier `Assets/` dans un projet vide) et d'appuyer
sur **Play** — la scène complète se crée toute seule.

Scripts générés (C#, compatibles Unity 2021+ / Input Manager classique) :

* `GameWorld.cs`      : construit la scène au démarrage (caméra, sol, joueur…).
* `PlayerController.cs`: déplacement + saut (2D via Rigidbody2D, 3D via CharacterController).
* `Coin.cs`           : pièce à ramasser (trigger).
* `GameManager.cs`    : score, condition de victoire, HUD (OnGUI).
"""

from __future__ import annotations

from typing import Dict

from ..core.spec import Dimension, Engine, GameSpec
from .base import EngineGenerator


class UnityGenerator(EngineGenerator):
    engine = Engine.UNITY
    supported_dimensions = (Dimension.D2, Dimension.D3)

    def build_files(self, spec: GameSpec) -> Dict[str, str]:
        is_3d = spec.dimension == Dimension.D3
        files: Dict[str, str] = {
            "Assets/Scripts/GameManager.cs": self._game_manager(spec),
            "Packages/manifest.json": self._manifest(),
            "ProjectSettings/ProjectVersion.txt": f"m_EditorVersion: {spec.unity_version}\n",
            ".gitignore": self._gitignore(),
            "README.md": self._game_readme(spec),
        }
        if is_3d:
            files["Assets/Scripts/GameWorld.cs"] = self._world_3d(spec)
            files["Assets/Scripts/PlayerController.cs"] = self._player_3d()
            files["Assets/Scripts/Coin.cs"] = self._coin_3d()
        else:
            files["Assets/Scripts/GameWorld.cs"] = self._world_2d(spec)
            files["Assets/Scripts/PlayerController.cs"] = self._player_2d()
            files["Assets/Scripts/Coin.cs"] = self._coin_2d()

        if self.llm is not None:
            from ..core.prompts import DESIGN_DOC_SYSTEM, design_doc_prompt

            try:
                doc = self.llm.complete(
                    design_doc_prompt(spec), system=DESIGN_DOC_SYSTEM,
                    temperature=0.5, max_tokens=1500,
                )
                if doc:
                    files["DESIGN.md"] = doc
            except Exception:
                pass
        return files

    def instructions(self, spec: GameSpec) -> str:
        return (
            f"Option A : Unity Hub → « Add project from disk » → sélectionne ce "
            f"dossier (Unity {spec.unity_version}) → ouvre → appuie sur Play.\n"
            f"Option B : crée un projet vide 3D/2D et copie le dossier Assets/ "
            f"dedans, puis Play.\n"
            f"La scène se construit automatiquement (RuntimeInitializeOnLoadMethod)."
        )

    # ------------------------------------------------------------------ #

    def _manifest(self) -> str:
        return """{
  "dependencies": {
    "com.unity.ugui": "1.0.0",
    "com.unity.modules.physics": "1.0.0",
    "com.unity.modules.physics2d": "1.0.0",
    "com.unity.modules.imgui": "1.0.0",
    "com.unity.modules.ui": "1.0.0"
  }
}
"""

    def _gitignore(self) -> str:
        return "[Ll]ibrary/\n[Tt]emp/\n[Oo]bj/\n[Bb]uild/\n[Ll]ogs/\n*.csproj\n*.sln\n"

    def _game_readme(self, spec: GameSpec) -> str:
        return f"""# {spec.title} (Unity)

Jeu **{spec.dimension.value.upper()} — {spec.genre}** généré par
**MxSystem Game Creator AI** pour **Unity {spec.unity_version}**.

## Lancer le jeu
**Option A — ouvrir le dossier directement**
1. Unity Hub → *Add* → *Add project from disk* → sélectionne ce dossier.
2. Ouvre le projet, puis appuie sur **Play**.

**Option B — projet vierge**
1. Crée un nouveau projet vide (modèle 2D ou 3D).
2. Copie le dossier `Assets/` de ce projet dans le tien.
3. Appuie sur **Play**.

> La scène complète (caméra, sol, joueur, pièces, HUD) se construit
> automatiquement au lancement grâce à `RuntimeInitializeOnLoadMethod` :
> aucune scène à assembler à la main.

## Commandes
- **Flèches / WASD** : se déplacer
- **Espace** : sauter
- **Échap** : quitter (dans un build)

## But
Ramasse toutes les pièces pour gagner.
"""

    # ------------------------------------------------------------------ #
    # C# — commun                                                         #
    # ------------------------------------------------------------------ #

    def _game_manager(self, spec: GameSpec) -> str:
        return """using UnityEngine;

// Score, condition de victoire et HUD — généré par MxSystem Game Creator AI.
public class GameManager : MonoBehaviour
{
    public static GameManager Instance;

    public int Total;
    public int Collected;
    private bool _won;

    void Awake()
    {
        Instance = this;
    }

    public void RegisterCoin()
    {
        Total++;
    }

    public void Collect()
    {
        Collected++;
        if (Total > 0 && Collected >= Total)
            _won = true;
    }

    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Escape))
            Application.Quit();
    }

    void OnGUI()
    {
        GUI.skin.label.fontSize = 22;
        GUI.color = Color.white;
        GUI.Label(new Rect(20, 16, 400, 40), "Pieces : " + Collected + " / " + Total);
        if (_won)
        {
            GUI.skin.label.fontSize = 40;
            GUI.color = Color.yellow;
            GUI.Label(new Rect(Screen.width / 2 - 200, Screen.height / 2 - 30, 400, 60),
                      "Gagne !");
        }
    }
}
"""

    # ------------------------------------------------------------------ #
    # C# — 2D                                                             #
    # ------------------------------------------------------------------ #

    def _world_2d(self, spec: GameSpec) -> str:
        return """using UnityEngine;

// Construit la scène 2D au lancement — généré par MxSystem Game Creator AI.
public static class GameWorld
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Build()
    {
        // GameManager
        var gm = new GameObject("GameManager").AddComponent<GameManager>();

        // Caméra orthographique
        var cam = Camera.main;
        if (cam == null)
            cam = new GameObject("Main Camera").AddComponent<Camera>();
        cam.orthographic = true;
        cam.orthographicSize = 6f;
        cam.transform.position = new Vector3(0f, 0f, -10f);
        cam.backgroundColor = new Color(0.4f, 0.6f, 0.85f);

        MakeBox("Ground", new Vector2(0f, -5f), new Vector2(24f, 1f),
                new Color(0.18f, 0.4f, 0.24f), false);
        MakeBox("Platform1", new Vector2(-4f, -2f), new Vector2(4f, 0.5f),
                new Color(0.35f, 0.28f, 0.2f), false);
        MakeBox("Platform2", new Vector2(2f, 0.5f), new Vector2(4f, 0.5f),
                new Color(0.35f, 0.28f, 0.2f), false);
        MakeBox("Platform3", new Vector2(6f, 2.5f), new Vector2(4f, 0.5f),
                new Color(0.35f, 0.28f, 0.2f), false);

        // Joueur
        var player = MakeBox("Player", new Vector2(-7f, -3f), new Vector2(0.8f, 1.1f),
                             new Color(0.29f, 0.56f, 0.89f), true);
        var rb = player.AddComponent<Rigidbody2D>();
        rb.freezeRotation = true;
        rb.gravityScale = 3f;
        player.AddComponent<PlayerController>();

        // Pièces
        MakeCoin(new Vector2(-4f, -1f), gm);
        MakeCoin(new Vector2(2f, 1.5f), gm);
        MakeCoin(new Vector2(6f, 3.5f), gm);
        MakeCoin(new Vector2(0f, -4f), gm);
    }

    static Sprite _sprite;
    static Sprite WhiteSprite()
    {
        if (_sprite == null)
        {
            var tex = Texture2D.whiteTexture;
            _sprite = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height),
                                    new Vector2(0.5f, 0.5f), tex.width);
        }
        return _sprite;
    }

    static GameObject MakeBox(string name, Vector2 pos, Vector2 size, Color color, bool dynamic)
    {
        var go = new GameObject(name);
        go.transform.position = pos;
        go.transform.localScale = size;
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = WhiteSprite();
        sr.color = color;
        go.AddComponent<BoxCollider2D>();
        return go;
    }

    static void MakeCoin(Vector2 pos, GameManager gm)
    {
        var go = new GameObject("Coin");
        go.transform.position = pos;
        go.transform.localScale = new Vector2(0.6f, 0.6f);
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = WhiteSprite();
        sr.color = new Color(1f, 0.84f, 0.1f);
        var col = go.AddComponent<CircleCollider2D>();
        col.isTrigger = true;
        go.AddComponent<Coin>();
        gm.RegisterCoin();
    }
}
"""

    def _player_2d(self) -> str:
        return """using UnityEngine;

// Déplacement plateforme 2D — généré par MxSystem Game Creator AI.
[RequireComponent(typeof(Rigidbody2D))]
public class PlayerController : MonoBehaviour
{
    public float Speed = 7f;
    public float JumpForce = 12f;

    private Rigidbody2D _rb;
    private bool _grounded;

    void Awake()
    {
        _rb = GetComponent<Rigidbody2D>();
    }

    void Update()
    {
        float x = Input.GetAxisRaw("Horizontal");
        _rb.velocity = new Vector2(x * Speed, _rb.velocity.y);

        if (Input.GetKeyDown(KeyCode.Space) && _grounded)
            _rb.velocity = new Vector2(_rb.velocity.x, JumpForce);
    }

    void OnCollisionStay2D(Collision2D c)
    {
        _grounded = true;
    }

    void OnCollisionExit2D(Collision2D c)
    {
        _grounded = false;
    }
}
"""

    def _coin_2d(self) -> str:
        return """using UnityEngine;

// Pièce 2D — généré par MxSystem Game Creator AI.
public class Coin : MonoBehaviour
{
    void Update()
    {
        transform.Rotate(0f, 0f, 120f * Time.deltaTime);
    }

    void OnTriggerEnter2D(Collider2D other)
    {
        if (other.GetComponent<PlayerController>() != null)
        {
            if (GameManager.Instance != null) GameManager.Instance.Collect();
            Destroy(gameObject);
        }
    }
}
"""

    # ------------------------------------------------------------------ #
    # C# — 3D                                                             #
    # ------------------------------------------------------------------ #

    def _world_3d(self, spec: GameSpec) -> str:
        return """using UnityEngine;

// Construit la scène 3D au lancement — généré par MxSystem Game Creator AI.
public static class GameWorld
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Build()
    {
        var gm = new GameObject("GameManager").AddComponent<GameManager>();

        // Lumière
        var lightGo = new GameObject("Sun");
        var light = lightGo.AddComponent<Light>();
        light.type = LightType.Directional;
        light.transform.rotation = Quaternion.Euler(50f, -30f, 0f);

        // Sol
        var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
        ground.name = "Ground";
        ground.transform.localScale = new Vector3(4f, 1f, 4f);
        Paint(ground, new Color(0.2f, 0.42f, 0.28f));

        // Joueur (capsule) avec CharacterController
        var player = GameObject.CreatePrimitive(PrimitiveType.Capsule);
        player.name = "Player";
        player.transform.position = new Vector3(0f, 1.1f, 0f);
        Paint(player, new Color(0.29f, 0.56f, 0.89f));
        Object.Destroy(player.GetComponent<Collider>());
        var cc = player.AddComponent<CharacterController>();
        cc.height = 2f;
        cc.center = new Vector3(0f, 0f, 0f);
        player.AddComponent<PlayerController>();

        // Caméra qui suit
        var cam = Camera.main;
        if (cam == null)
            cam = new GameObject("Main Camera").AddComponent<Camera>();
        cam.transform.SetParent(player.transform, false);
        cam.transform.localPosition = new Vector3(0f, 5f, -9f);
        cam.transform.localRotation = Quaternion.Euler(25f, 0f, 0f);

        // Pièces
        Vector2[] pts = { new Vector2(-8, -8), new Vector2(8, -8),
                          new Vector2(-8, 8), new Vector2(8, 8), new Vector2(0, 6) };
        foreach (var p in pts) MakeCoin(new Vector3(p.x, 1f, p.y), gm);
    }

    static void Paint(GameObject go, Color color)
    {
        var mr = go.GetComponent<MeshRenderer>();
        if (mr != null) mr.material.color = color;
    }

    static void MakeCoin(Vector3 pos, GameManager gm)
    {
        var go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        go.name = "Coin";
        go.transform.position = pos;
        go.transform.localScale = new Vector3(0.9f, 0.06f, 0.9f);
        Paint(go, new Color(1f, 0.84f, 0.1f));
        var col = go.GetComponent<Collider>();
        col.isTrigger = true;
        go.AddComponent<Coin>();
        gm.RegisterCoin();
    }
}
"""

    def _player_3d(self) -> str:
        return """using UnityEngine;

// Déplacement 3D (CharacterController) — généré par MxSystem Game Creator AI.
[RequireComponent(typeof(CharacterController))]
public class PlayerController : MonoBehaviour
{
    public float Speed = 6f;
    public float JumpVelocity = 6f;
    public float Gravity = 16f;

    private CharacterController _cc;
    private float _vy;

    void Awake()
    {
        _cc = GetComponent<CharacterController>();
    }

    void Update()
    {
        float x = Input.GetAxisRaw("Horizontal");
        float z = Input.GetAxisRaw("Vertical");
        Vector3 move = new Vector3(x, 0f, z);
        if (move.sqrMagnitude > 1f) move.Normalize();

        if (_cc.isGrounded)
        {
            _vy = -1f;
            if (Input.GetKeyDown(KeyCode.Space))
                _vy = JumpVelocity;
        }
        else
        {
            _vy -= Gravity * Time.deltaTime;
        }

        Vector3 velocity = move * Speed + Vector3.up * _vy;
        _cc.Move(velocity * Time.deltaTime);

        if (transform.position.y < -8f)
        {
            _cc.enabled = false;
            transform.position = new Vector3(0f, 1.1f, 0f);
            _cc.enabled = true;
        }
    }
}
"""

    def _coin_3d(self) -> str:
        return """using UnityEngine;

// Pièce 3D — généré par MxSystem Game Creator AI.
public class Coin : MonoBehaviour
{
    void Update()
    {
        transform.Rotate(0f, 120f * Time.deltaTime, 0f);
    }

    void OnTriggerEnter(Collider other)
    {
        if (other.GetComponent<PlayerController>() != null)
        {
            if (GameManager.Instance != null) GameManager.Instance.Collect();
            Destroy(gameObject);
        }
    }
}
"""
