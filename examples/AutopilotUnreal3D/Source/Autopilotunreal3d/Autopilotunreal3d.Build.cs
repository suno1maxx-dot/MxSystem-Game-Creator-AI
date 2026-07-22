using UnrealBuildTool;

public class Autopilotunreal3d : ModuleRules
{
    public Autopilotunreal3d(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(
            new string[] { "Core", "CoreUObject", "Engine", "InputCore" });
    }
}
