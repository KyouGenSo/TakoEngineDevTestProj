#include "Shuttle.h"
#include "Actor.h"

#include <algorithm>
#include <cmath>

void Shuttle::BeginPlay() {
    home_ = GetOwner()->GetTransform().translate;
}

void Shuttle::Tick(float deltaTime) {
    const float cycle = travel_ + wait_;
    time_             = std::fmod(time_ + deltaTime, cycle);
    const float time  = std::fmod(time_ + phase_ * cycle, cycle);

    GetOwner()->GetTransform().translate = home_ + distance_ * std::min(time / travel_, 1.0f);
    if (Tako::Actor* signal = GetOwner()->Resolve(signal_)) {
        signal->SetActive(time < travel_);
    }
}
