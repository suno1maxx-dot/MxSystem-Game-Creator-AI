using UnityEngine;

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
