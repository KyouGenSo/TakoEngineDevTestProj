// Script/ComponentSamples.h
#pragma once
#include "Script.h"

/// <summary>
/// 同じ Actor のコンポーネントを、スクリプトから使う例
/// </summary>
TCLASS()
class ComponentSamples : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

private: //非公開関数
    void UseMesh();
    void UseCollider();
    void UseAudio();
    void UseParticle();
    void UseUI();
    void UseBehaviorTree();
    void UseCamera();
    void UseScript();
    void UseRaycast();
    void UseShapeQueries();
    void UseIgnoreCollision();
};
