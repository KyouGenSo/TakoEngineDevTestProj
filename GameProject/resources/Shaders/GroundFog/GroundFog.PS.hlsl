// 地面の霧：視線が霧の中を通る長さから濃さを決める。奥の物（gDepthTexture）までが近い所は薄くなるので、物との境目に線が出ない
#include "GroundFog.hlsli"
#include "Light.hlsli"

Texture2D<float> gDepthTexture : register(t9); // 不透明までを描いたシーンの深度（エンジンが渡す）

// 深度バッファの値を、視点からの奥行き（ビュー空間の z）に直す
float ViewDepthOf(float depth)
{
    float4 view = mul(float4(0.0, 0.0, depth, 1.0), gView.projInverse);
    return view.z / view.w;
}

float4 main(FogVertex input) : SV_TARGET
{
    float4 field = gFogField.Sample(gLinearClamp, input.fieldUv);

    // 視線が霧の中を通る長さ：下の地面までと、奥の物までの、短い方
    float3 toPixel = input.worldPos - gView.worldPos;
    float range = length(toPixel);
    float toGround = input.thickness / max(-toPixel.y / range, 0.15);
    float sceneDepth = ViewDepthOf(gDepthTexture.SampleLevel(gPointClamp, input.pos.xy / gView.screenSize, 0));
    float toScene = max(sceneDepth - input.viewDepth, 0.0) * range / input.viewDepth;
    float path = min(toGround, toScene);

    // 模様は、流れでずれた位置で引く（流れに乗って伸び、渦を巻く）。時間でもゆっくり形を変える
    float3 patternPosition = float3((input.worldPos.xz - field.ba) * gMaterial.detailScale, gView.time * 0.12);
    // 引く位置を別のノイズでずらして、丸い塊を筋のある形に崩す
    float2 warp = float2(FogNoise(patternPosition * 0.5 + 17.0), FogNoise(patternPosition * 0.5 + 43.0)) - 0.5;
    float cloud = FogCloud(patternPosition + float3(warp * 2.0, 0.0));
    // ノイズは 0.5 の周りに固まるので、幅を広げて、薄い所と濃い所をはっきり分ける
    float pattern = lerp(1.0, smoothstep(0.25, 0.75, cloud) * 2.0, gMaterial.detail);

    float alpha = 1.0 - exp(-gMaterial.density * field.r * pattern * path);
    alpha *= saturate(toScene / max(gMaterial.softDepth, 0.001)) * gMaterial.color.a;

    // ponytail: スポットライトと影は受けない。要るなら HalfTone.PS.hlsl と同じ形で足す
    float3 normal = normalize(input.normal);
    float3 light = gDirectionalLight.color.rgb * gDirectionalLight.intensity * lerp(1.0, saturate(dot(normal, -gDirectionalLight.direction)), gMaterial.lit);
    for (int i = 0; i < gNumPointLights; i++)
    {
        PointLight lamp = gPointLights[i];
        float attenuation = lamp.enable != 0 ? PointLightAttenuation(lamp, input.worldPos) : 0.0;
        float3 toLamp = normalize(lamp.position - input.worldPos);
        light += lamp.color.rgb * lamp.intensity * attenuation * lerp(1.0, saturate(dot(normal, toLamp)), gMaterial.lit);
    }

    return float4(gMaterial.color.rgb * (light + gMaterial.ambient), alpha);
}
