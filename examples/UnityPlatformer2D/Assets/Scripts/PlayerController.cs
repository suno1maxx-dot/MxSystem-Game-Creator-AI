using UnityEngine;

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
