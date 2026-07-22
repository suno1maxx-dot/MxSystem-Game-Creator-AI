using UnrealBuildTool;

public class Unrealcollector3d : ModuleRules
{
    public Unrealcollector3d(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(
            new string[] { "Core", "CoreUObject", "Engine", "InputCore" });
    }
}
