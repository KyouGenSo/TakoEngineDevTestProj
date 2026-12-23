// PbrDemoDissolve: 模様に沿って面を消し、消える境目を光らせる
#include "PBR.hlsli"
#include "PerlinNoise3D.hlsli"

struct Material : PbrMaterial
{
    float3 edgeColor;
    float edgeIntensity;
    float dissolve;   // 0 で全部残り、1 で全部消える
    float edgeWidth;
    float noiseScale; // 大きいほど、模様が細かい
};

ConstantBuffer<Material> gMaterial : register(b0);

float4 main(VertexShaderOutput input, bool isFront : SV_IsFrontFace) : SV_TARGET
{
    Material material = gMaterial;
    float remaining = saturate(perlinNoise3D(input.worldPos * material.noiseScale) * 0.5 + 0.5) - material.dissolve * 1.001;
    clip(remaining);

    // 穴から見える裏の面は、法線をカメラの側へ向ける
    input.normal *= isFront ? 1.0 : -1.0;
    PbrSurface surface = GetPbrSurface(input, material);
    float edge = 1.0 - smoothstep(0.0, max(material.edgeWidth, 0.0001), remaining);
    surface.emissive += material.edgeColor * material.edgeIntensity * edge * (material.dissolve > 0.0 ? 1.0 : 0.0);
    return ShadePbr(input, surface);
}
