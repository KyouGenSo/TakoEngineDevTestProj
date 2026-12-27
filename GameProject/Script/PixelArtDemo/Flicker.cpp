#include "Flicker.h"
#include "Actor.h"

#include <cmath>

namespace {
    constexpr float kBlinkSeconds = 0.18f;  // 消えて、また点くまで
}

void Flicker::Tick(float deltaTime) {
    time_             = std::fmod(time_ + deltaTime, interval_);
    const bool isDark = time_ < kBlinkSeconds * blinks_ && std::fmod(time_, kBlinkSeconds) < kBlinkSeconds * 0.5f;
    for (Tako::Actor* child : GetOwner()->GetChildren()) {
        child->SetActive(!isDark);
    }
}
