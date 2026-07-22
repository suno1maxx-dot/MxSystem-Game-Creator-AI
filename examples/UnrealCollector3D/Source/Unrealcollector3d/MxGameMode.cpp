#include "MxGameMode.h"
#include "MxCharacter.h"
#include "MxCoin.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"

AMxGameMode::AMxGameMode()
{
    PrimaryActorTick.bCanEverTick = true;
    DefaultPawnClass = AMxCharacter::StaticClass();
}

void AMxGameMode::BeginPlay()
{
    Super::BeginPlay();
    SpawnFloor();
    SpawnCoins();
}

void AMxGameMode::SpawnFloor()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }
    FActorSpawnParameters Params;
    AStaticMeshActor* Floor = World->SpawnActor<AStaticMeshActor>(
        FVector(0.0f, 0.0f, -50.0f), FRotator::ZeroRotator, Params);
    if (!Floor)
    {
        return;
    }
    UStaticMeshComponent* Comp = Floor->GetStaticMeshComponent();
    Comp->SetMobility(EComponentMobility::Movable);
    UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
    if (Cube)
    {
        Comp->SetStaticMesh(Cube);
    }
    Floor->SetActorScale3D(FVector(40.0f, 40.0f, 1.0f));
    Comp->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
}

void AMxGameMode::SpawnCoins()
{
    UWorld* World = GetWorld();
    if (!World)
    {
        return;
    }
    const FVector Points[] = {
        FVector(400.0f, 400.0f, 100.0f),
        FVector(-400.0f, 400.0f, 100.0f),
        FVector(400.0f, -400.0f, 100.0f),
        FVector(-400.0f, -400.0f, 100.0f),
        FVector(0.0f, 0.0f, 100.0f),
    };
    for (const FVector& P : Points)
    {
        if (World->SpawnActor<AMxCoin>(P, FRotator::ZeroRotator))
        {
            Total++;
        }
    }
}

void AMxGameMode::AddScore()
{
    Collected++;
}

void AMxGameMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (GEngine)
    {
        const FString Msg = FString::Printf(TEXT("Pieces : %d / %d"), Collected, Total);
        GEngine->AddOnScreenDebugMessage(1, 0.0f, FColor::Yellow, Msg);
        if (Total > 0 && Collected >= Total)
        {
            GEngine->AddOnScreenDebugMessage(2, 0.0f, FColor::Green, TEXT("Gagne !"));
        }
    }
}
