#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "MxGameMode.generated.h"

// Regles du jeu : cree le monde et gere le score — genere par MxSystem.
UCLASS()
class AUTOPILOTUNREAL3D_API AMxGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AMxGameMode();

    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    void AddScore();

private:
    void SpawnFloor();
    void SpawnCoins();

    int32 Total = 0;
    int32 Collected = 0;
};
