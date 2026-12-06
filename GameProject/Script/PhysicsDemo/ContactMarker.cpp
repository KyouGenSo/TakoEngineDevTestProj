#include "ContactMarker.h"
#include "Actor.h"
#include "ColorFunc.h"
#include "LineRenderer.h"
#include "Logger.h"

namespace {
    constexpr Tako::Color kArrowColor{ 1.0f, 0.9f, 0.1f, 1.0f };
    constexpr float       kPointRadius = 0.08f;
    constexpr float       kMinLength   = 0.3f;  // 強さが 0（Trigger）でも、向きが見える長さ
}

void ContactMarker::OnCollisionEnter(const Tako::Collision& collision) {
    Tako::Logger::Log("%s hit %s: point (%.2f, %.2f, %.2f) normal (%.2f, %.2f, %.2f) relative velocity (%.2f, %.2f, %.2f) impulse %.2f\n",
        GetOwner()->GetName().c_str(), collision.actor->GetName().c_str(),
        collision.point.x, collision.point.y, collision.point.z,
        collision.normal.x, collision.normal.y, collision.normal.z,
        collision.relativeVelocity.x, collision.relativeVelocity.y, collision.relativeVelocity.z, collision.impulse);

    if (static_cast<int32_t>(hits_.size()) >= maxHits_) {
        hits_.erase(hits_.begin());
    }
    // 相手の Actor は後で消えることがあるので、持たない
    hits_.push_back(collision);
    hits_.back().actor = nullptr;
}

void ContactMarker::Draw() {
    Tako::LineRenderer* lines = Tako::LineRenderer::GetInstance();
    for (const Tako::Collision& hit : hits_) {
        lines->DrawSphere(hit.point, kPointRadius, kArrowColor);
        lines->DrawArrow(hit.point, hit.point + hit.normal * (kMinLength + hit.impulse * lengthPerImpulse_), kArrowColor);
    }
}
