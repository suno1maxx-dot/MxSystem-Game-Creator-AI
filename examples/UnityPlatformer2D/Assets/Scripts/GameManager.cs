using UnityEngine;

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
