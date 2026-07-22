using UnrealBuildTool;
using System.Collections.Generic;

public class Unrealcollector3dEditorTarget : TargetRules
{
    public Unrealcollector3dEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("Unrealcollector3d");
    }
}
