using UnityEngine;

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
