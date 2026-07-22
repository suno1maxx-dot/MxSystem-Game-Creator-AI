using UnrealBuildTool;
using System.Collections.Generic;

public class Unrealcollector3dTarget : TargetRules
{
    public Unrealcollector3dTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("Unrealcollector3d");
    }
}
