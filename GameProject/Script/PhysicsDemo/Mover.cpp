#include "Mover.h"
#include "Actor.h"

#include <cmath>
#include <numbers>

void Mover::BeginPlay() {
    start_ = GetOwner()->GetTransform().translate;
}

void Mover::Tick(float deltaTime) {
    time_ += deltaTime;
    // 両端で速さが 0 になる往復（0 → 1 → 0）
    const float t = 0.5f - 0.5f * std::cos(2.0f * std::numbers::pi_v<float> * time_ / period_);
    GetOwner()->GetTransform().translate = start_ + travel_ * t;
}
