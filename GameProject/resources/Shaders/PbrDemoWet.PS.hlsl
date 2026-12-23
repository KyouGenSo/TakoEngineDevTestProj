// PbrDemoWet: 濡れた所を暗く、滑らかにする
#include "PBR.hlsli"
#include "PerlinNoise3D.hlsli"

struct Material : PbrMaterial
{
    float wetness;    // 0 で乾き、1 で全部濡れる
    float noiseScale; // 大きいほど、濡れ方の模様が細かい
};

ConstantBuffer<Material> gMaterial : register(b0);

float4 main(VertexShaderOutput input) : SV_TARGET
{
    Material material = gMaterial;
    PbrSurface surface = GetPbrSurface(input, material);
    float noise = saturate(perlinNoise3D(input.worldPos * material.noiseScale) * 0.5 + 0.5);
    float wet = smoothstep(0.0, 0.1, material.wetness * 1.1 - noise);

    // 水がしみた面は暗くなる。水の膜は凹凸を埋めるので、滑らかで平らになる
    surface.baseColor *= lerp(1.0, 0.45, wet);
    surface.roughness = lerp(surface.roughness, 0.08, wet);
    surface.normal = normalize(lerp(surface.normal, normalize(input.normal), wet * 0.8));
    return ShadePbr(input, surface);
}
