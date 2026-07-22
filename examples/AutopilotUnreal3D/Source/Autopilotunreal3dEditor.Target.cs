using UnrealBuildTool;
using System.Collections.Generic;

public class Autopilotunreal3dEditorTarget : TargetRules
{
    public Autopilotunreal3dEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("Autopilotunreal3d");
    }
}
