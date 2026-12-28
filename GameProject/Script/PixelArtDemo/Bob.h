#pragma once
#include "Script.h"
#include "Transform.h"
#include "Vector3.h"

/// <summary>
/// Actor の位置・向き・大きさを、ゆっくり行ったり来たりさせる（寝息・寄せる波・首振りなど）
/// </summary>
TCLASS()
class Bob : public Tako::Script {
    GENERATED_BODY()

public: //メンバー関数
    void BeginPlay() override;

    void Tick(float deltaTime) override;

private: //メンバー変数
    TPROPERTY(Edit, Tooltip = "元の位置から、片側へ動く距離", Speed = 0.01)
    Tako::Vector3 move_{};
    TPROPERTY(Edit, Tooltip = "元の向きから、片側へ回る角度（ラジアン）", Speed = 0.01)
    Tako::Vector3 turn_{};
    TPROPERTY(Edit, Tooltip = "元の大きさに対する、伸び縮みの割合", Speed = 0.01)
    Tako::Vector3 stretch_{};
    TPROPERTY(Edit, Tooltip = "1 往復の時間（秒）", ClampMin = 0.1, Speed = 0.05)
    float         period_ = 4.0f;
    TPROPERTY(Edit, Tooltip = "始まりのずれ（0〜1 で 1 往復）", Speed = 0.01)
    float         phase_  = 0.0f;

    Tako::Transform home_{};
    float           time_ = 0.0f;
};
