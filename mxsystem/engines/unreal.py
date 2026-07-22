"""Générateur de projets Unreal Engine 5 (C++).

Unreal utilise des niveaux `.umap` binaires : impossible à écrire de façon fiable
sans l'éditeur. MxSystem génère donc un **squelette C++ complet et compilable**
qui construit tout par code au lancement (sol, joueur, caméra, pièces, score),
de sorte que n'importe quel niveau vide devienne jouable.

Étapes côté utilisateur (inévitables avec Unreal) :

1. Clic droit sur le fichier `.uproject` → *Generate Visual Studio / Xcode
   project files*.
2. Ouvrir la solution et **compiler** (ou ouvrir le `.uproject`, l'éditeur
   propose de compiler les modules).
3. Dans l'éditeur, ouvrir un niveau vide et appuyer sur **Play** : le GameMode
   généré crée le sol, le joueur et les pièces automatiquement.

Classes générées : `AMxCharacter`, `AMxCoin`, `AMxGameMode`.
"""

from __future__ import annotations

from typing import Dict

from ..core.spec import Engine, GameSpec
from .base import EngineGenerator


class UnrealGenerator(EngineGenerator):
    engine = Engine.UNREAL

    def build_files(self, spec: GameSpec) -> Dict[str, str]:
        module = spec.class_name  # nom de module C++ valide (PascalCase)
        api = module.upper() + "_API"
        src = f"Source/{module}"
        files: Dict[str, str] = {
            f"{module}.uproject": self._uproject(spec, module),
            f"Source/{module}.Target.cs": self._target(module, "Game"),
            f"Source/{module}Editor.Target.cs": self._target(module, "Editor"),
            f"{src}/{module}.Build.cs": self._build_cs(module),
            f"{src}/{module}.cpp": self._module_cpp(module),
            f"{src}/{module}.h": "#pragma once\n\n#include \"CoreMinimal.h\"\n",
            f"{src}/MxCharacter.h": self._character_h(api),
            f"{src}/MxCharacter.cpp": self._character_cpp(module),
            f"{src}/MxCoin.h": self._coin_h(api),
            f"{src}/MxCoin.cpp": self._coin_cpp(module),
            f"{src}/MxGameMode.h": self._gamemode_h(api),
            f"{src}/MxGameMode.cpp": self._gamemode_cpp(module),
            "Config/DefaultEngine.ini": self._default_engine(module),
            "Config/DefaultGame.ini": "[/Script/EngineSettings.GeneralProjectSettings]\n"
                                      f"ProjectName={spec.title}\n",
            "Config/DefaultInput.ini": self._default_input(),
            ".gitignore": "Binaries/\nIntermediate/\nDerivedDataCache/\nSaved/\n"
                          "*.sln\n.vs/\n",
            "README.md": self._game_readme(spec, module),
        }

        # Scripts Python éditeur : agissent directement DANS l'éditeur Unreal
        # (construction du niveau, spawn d'acteurs, sauvegarde de la map).
        from ..unreal_bridge.actions import editor_scripts

        files.update(editor_scripts(spec))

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
        module = spec.class_name
        return (
            f"1) Clic droit sur {module}.uproject → « Generate project files ».\n"
            f"2) Compile le module (via l'IDE, ou l'éditeur le propose au 1er lancement).\n"
            f"3) Ouvre un niveau vide et appuie sur Play : le GameMode crée le sol, "
            f"le joueur et les pièces. Requiert Unreal {spec.unreal_version}."
        )

    # ------------------------------------------------------------------ #
    # Fichiers projet / build                                            #
    # ------------------------------------------------------------------ #

    def _uproject(self, spec: GameSpec, module: str) -> str:
        return f"""{{
  "FileVersion": 3,
  "EngineAssociation": "{spec.unreal_version}",
  "Category": "",
  "Description": "Genere par MxSystem Game Creator AI",
  "Modules": [
    {{
      "Name": "{module}",
      "Type": "Runtime",
      "LoadingPhase": "Default"
    }}
  ]
}}
"""

    def _target(self, module: str, kind: str) -> str:
        suffix = "Editor" if kind == "Editor" else ""
        return f"""using UnrealBuildTool;
using System.Collections.Generic;

public class {module}{suffix}Target : TargetRules
{{
    public {module}{suffix}Target(TargetInfo Target) : base(Target)
    {{
        Type = TargetType.{kind};
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("{module}");
    }}
}}
"""

    def _build_cs(self, module: str) -> str:
        return f"""using UnrealBuildTool;

public class {module} : ModuleRules
{{
    public {module}(ReadOnlyTargetRules Target) : base(Target)
    {{
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(
            new string[] {{ "Core", "CoreUObject", "Engine", "InputCore" }});
    }}
}}
"""

    def _module_cpp(self, module: str) -> str:
        return f"""#include "{module}.h"
#include "Modules/ModuleManager.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, {module}, "{module}");
"""

    def _default_engine(self, module: str) -> str:
        return f"""[/Script/EngineSettings.GameMapsSettings]
GlobalDefaultGameMode=/Script/{module}.MxGameMode
"""

    def _default_input(self) -> str:
        return """[/Script/Engine.InputSettings]
+AxisMappings=(AxisName="MoveForward",Scale=1.000000,Key=W)
+AxisMappings=(AxisName="MoveForward",Scale=-1.000000,Key=S)
+AxisMappings=(AxisName="MoveForward",Scale=1.000000,Key=Up)
+AxisMappings=(AxisName="MoveForward",Scale=-1.000000,Key=Down)
+AxisMappings=(AxisName="MoveRight",Scale=1.000000,Key=D)
+AxisMappings=(AxisName="MoveRight",Scale=-1.000000,Key=A)
+AxisMappings=(AxisName="MoveRight",Scale=1.000000,Key=Right)
+AxisMappings=(AxisName="MoveRight",Scale=-1.000000,Key=Left)
+ActionMappings=(ActionName="Jump",Key=SpaceBar)
"""

    # ------------------------------------------------------------------ #
    # C++ — Character                                                     #
    # ------------------------------------------------------------------ #

    def _character_h(self, api: str) -> str:
        return f"""#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "MxCharacter.generated.h"

class UCameraComponent;
class USpringArmComponent;
class UStaticMeshComponent;

// Personnage jouable — genere par MxSystem Game Creator AI.
UCLASS()
class {api} AMxCharacter : public ACharacter
{{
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
}};
"""

    def _character_cpp(self, module: str) -> str:
        return f"""#include "MxCharacter.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/StaticMeshComponent.h"
#include "UObject/ConstructorHelpers.h"

AMxCharacter::AMxCharacter()
{{
    PrimaryActorTick.bCanEverTick = false;

    SpringArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("SpringArm"));
    SpringArm->SetupAttachment(RootComponent);
    SpringArm->TargetArmLength = 600.0f;
    SpringArm->SetRelativeRotation(FRotator(-35.0f, 0.0f, 0.0f));
    SpringArm->bUsePawnControlRotation = false;
    SpringArm->bInheritPitch = false;
    SpringArm->bInheritYaw = false;
    SpringArm->bInheritRoll = false;

    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
    Camera->SetupAttachment(SpringArm);

    Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
    Body->SetupAttachment(RootComponent);
    Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(
        TEXT("/Engine/BasicShapes/Cube.Cube"));
    if (CubeMesh.Succeeded())
    {{
        Body->SetStaticMesh(CubeMesh.Object);
    }}
    Body->SetRelativeScale3D(FVector(0.55f, 0.55f, 0.9f));
    Body->SetRelativeLocation(FVector(0.0f, 0.0f, 0.0f));

    bUseControllerRotationYaw = false;
    GetCharacterMovement()->bOrientRotationToMovement = true;
    GetCharacterMovement()->JumpZVelocity = 550.0f;
}}

void AMxCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    PlayerInputComponent->BindAxis("MoveForward", this, &AMxCharacter::MoveForward);
    PlayerInputComponent->BindAxis("MoveRight", this, &AMxCharacter::MoveRight);
    PlayerInputComponent->BindAction("Jump", IE_Pressed, this, &ACharacter::Jump);
    PlayerInputComponent->BindAction("Jump", IE_Released, this, &ACharacter::StopJumping);
}}

void AMxCharacter::MoveForward(float Value)
{{
    if (Value != 0.0f)
    {{
        AddMovementInput(FVector::ForwardVector, Value);
    }}
}}

void AMxCharacter::MoveRight(float Value)
{{
    if (Value != 0.0f)
    {{
        AddMovementInput(FVector::RightVector, Value);
    }}
}}
"""

    # ------------------------------------------------------------------ #
    # C++ — Coin                                                          #
    # ------------------------------------------------------------------ #

    def _coin_h(self, api: str) -> str:
        return f"""#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MxCoin.generated.h"

class USphereComponent;
class UStaticMeshComponent;

// Piece a ramasser — genere par MxSystem Game Creator AI.
UCLASS()
class {api} AMxCoin : public AActor
{{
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
}};
"""

    def _coin_cpp(self, module: str) -> str:
        return f"""#include "MxCoin.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Pawn.h"
#include "MxGameMode.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/ConstructorHelpers.h"

AMxCoin::AMxCoin()
{{
    PrimaryActorTick.bCanEverTick = true;

    Trigger = CreateDefaultSubobject<USphereComponent>(TEXT("Trigger"));
    Trigger->InitSphereRadius(70.0f);
    Trigger->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Trigger->SetCollisionResponseToAllChannels(ECR_Overlap);
    RootComponent = Trigger;

    Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
    Mesh->SetupAttachment(RootComponent);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> CylMesh(
        TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    if (CylMesh.Succeeded())
    {{
        Mesh->SetStaticMesh(CylMesh.Object);
    }}
    Mesh->SetRelativeScale3D(FVector(0.8f, 0.8f, 0.1f));
}}

void AMxCoin::BeginPlay()
{{
    Super::BeginPlay();
    Trigger->OnComponentBeginOverlap.AddDynamic(this, &AMxCoin::OnOverlap);
}}

void AMxCoin::Tick(float DeltaSeconds)
{{
    Super::Tick(DeltaSeconds);
    AddActorLocalRotation(FRotator(0.0f, 120.0f * DeltaSeconds, 0.0f));
}}

void AMxCoin::OnOverlap(UPrimitiveComponent* OverlappedComp, AActor* OtherActor,
                        UPrimitiveComponent* OtherComp, int32 OtherBodyIndex,
                        bool bFromSweep, const FHitResult& SweepResult)
{{
    if (OtherActor && OtherActor->IsA(APawn::StaticClass()))
    {{
        if (AMxGameMode* GM = Cast<AMxGameMode>(UGameplayStatics::GetGameMode(this)))
        {{
            GM->AddScore();
        }}
        Destroy();
    }}
}}
"""

    # ------------------------------------------------------------------ #
    # C++ — GameMode                                                      #
    # ------------------------------------------------------------------ #

    def _gamemode_h(self, api: str) -> str:
        return f"""#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "MxGameMode.generated.h"

// Regles du jeu : cree le monde et gere le score — genere par MxSystem.
UCLASS()
class {api} AMxGameMode : public AGameModeBase
{{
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
}};
"""

    def _gamemode_cpp(self, module: str) -> str:
        return f"""#include "MxGameMode.h"
#include "MxCharacter.h"
#include "MxCoin.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"

AMxGameMode::AMxGameMode()
{{
    PrimaryActorTick.bCanEverTick = true;
    DefaultPawnClass = AMxCharacter::StaticClass();
}}

void AMxGameMode::BeginPlay()
{{
    Super::BeginPlay();
    SpawnFloor();
    SpawnCoins();
}}

void AMxGameMode::SpawnFloor()
{{
    UWorld* World = GetWorld();
    if (!World)
    {{
        return;
    }}
    FActorSpawnParameters Params;
    AStaticMeshActor* Floor = World->SpawnActor<AStaticMeshActor>(
        FVector(0.0f, 0.0f, -50.0f), FRotator::ZeroRotator, Params);
    if (!Floor)
    {{
        return;
    }}
    UStaticMeshComponent* Comp = Floor->GetStaticMeshComponent();
    Comp->SetMobility(EComponentMobility::Movable);
    UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
    if (Cube)
    {{
        Comp->SetStaticMesh(Cube);
    }}
    Floor->SetActorScale3D(FVector(40.0f, 40.0f, 1.0f));
    Comp->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
}}

void AMxGameMode::SpawnCoins()
{{
    UWorld* World = GetWorld();
    if (!World)
    {{
        return;
    }}
    const FVector Points[] = {{
        FVector(400.0f, 400.0f, 100.0f),
        FVector(-400.0f, 400.0f, 100.0f),
        FVector(400.0f, -400.0f, 100.0f),
        FVector(-400.0f, -400.0f, 100.0f),
        FVector(0.0f, 0.0f, 100.0f),
    }};
    for (const FVector& P : Points)
    {{
        if (World->SpawnActor<AMxCoin>(P, FRotator::ZeroRotator))
        {{
            Total++;
        }}
    }}
}}

void AMxGameMode::AddScore()
{{
    Collected++;
}}

void AMxGameMode::Tick(float DeltaSeconds)
{{
    Super::Tick(DeltaSeconds);
    if (GEngine)
    {{
        const FString Msg = FString::Printf(TEXT("Pieces : %d / %d"), Collected, Total);
        GEngine->AddOnScreenDebugMessage(1, 0.0f, FColor::Yellow, Msg);
        if (Total > 0 && Collected >= Total)
        {{
            GEngine->AddOnScreenDebugMessage(2, 0.0f, FColor::Green, TEXT("Gagne !"));
        }}
    }}
}}
"""

    def _game_readme(self, spec: GameSpec, module: str) -> str:
        return f"""# {spec.title} (Unreal Engine)

Squelette **C++** généré par **MxSystem Game Creator AI** pour
**Unreal Engine {spec.unreal_version}**.

## Compiler & lancer
1. Clic droit sur `{module}.uproject` → **Generate Visual Studio project files**
   (ou l'équivalent Xcode/Rider).
2. Compile le module (via l'IDE, ou ouvre le `.uproject` : l'éditeur propose de
   recompiler).
3. Dans l'éditeur, ouvre **un niveau vide** puis **Play**.

> Le GameMode `AMxGameMode` crée automatiquement le **sol**, le **joueur** et
> les **pièces** au lancement : aucun niveau à assembler à la main.

## Commandes
- **ZQSD / WASD / flèches** : se déplacer
- **Espace** : sauter

## But
Ramasse toutes les pièces (le compteur s'affiche à l'écran).
"""
