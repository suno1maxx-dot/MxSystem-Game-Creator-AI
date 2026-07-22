using UnrealBuildTool;
using System.Collections.Generic;

public class Autopilotunreal3dTarget : TargetRules
{
    public Autopilotunreal3dTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("Autopilotunreal3d");
    }
}
