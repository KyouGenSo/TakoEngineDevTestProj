// PbrDemoRim: PBR の材質に、縁の光を足す
#include "PBR.hlsli"

struct Material : PbrMaterial
{
    float3 rimColor;
    float rimPower; // 大きいほど、縁の光が細くなる
};

ConstantBuffer<Material> gMaterial : register(b0);

float4 main(VertexShaderOutput input) : SV_TARGET
{
    Material material = gMaterial;
    PbrSurface surface = GetPbrSurface(input, material);
    float rim = pow(1.0 - saturate(dot(surface.normal, PbrViewDirection(input))), material.rimPower);
    surface.emissive += material.rimColor * rim;
    return ShadePbr(input, surface);
}
