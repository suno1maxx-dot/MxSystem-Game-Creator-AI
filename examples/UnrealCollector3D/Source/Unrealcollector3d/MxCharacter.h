#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "MxCharacter.generated.h"

class UCameraComponent;
class USpringArmComponent;
class UStaticMeshComponent;

// Personnage jouable — genere par MxSystem Game Creator AI.
UCLASS()
class UNREALCOLLECTOR3D_API AMxCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    AMxCharacter();

protected:
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

    void MoveForward(float Value);
    void MoveRight(float Value);

    UPROPERTY(VisibleAnywhere)
    USpringArmComponent* SpringArm;

    UPROPERTY(VisibleAnywhere)
    UCameraComponent* Camera;

    UPROPERTY(VisibleAnywhere)
    UStaticMeshComponent* Body;
};
