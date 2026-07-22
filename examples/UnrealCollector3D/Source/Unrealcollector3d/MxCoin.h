#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MxCoin.generated.h"

class USphereComponent;
class UStaticMeshComponent;

// Piece a ramasser — genere par MxSystem Game Creator AI.
UCLASS()
class UNREALCOLLECTOR3D_API AMxCoin : public AActor
{
    GENERATED_BODY()

public:
    AMxCoin();
    virtual void Tick(float DeltaSeconds) override;

protected:
    virtual void BeginPlay() override;

    UFUNCTION()
    void OnOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor,
                   UPrimitiveComponent* OtherComp, int32 OtherBodyIndex,
                   bool bFromSweep, const FHitResult& SweepResult);

    UPROPERTY(VisibleAnywhere)
    USphereComponent* Trigger;

    UPROPERTY(VisibleAnywhere)
    UStaticMeshComponent* Mesh;
};
