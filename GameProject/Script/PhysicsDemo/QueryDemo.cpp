#include "QueryDemo.h"
#include "Actor.h"
#include "LineRenderer.h"
#include "Mat4x4Func.h"
#include "OBB.h"
#include "PhysicsWorld.h"
#include "QuatFunc.h"
#include "Quaternion.h"

#include <optional>
#include <vector>

namespace {
    constexpr Tako::Color kHitColor{ 0.2f, 1.0f, 0.3f, 1.0f };
    constexpr Tako::Color kMissColor{ 0.6f, 0.6f, 0.6f, 1.0f };
    constexpr Tako::Color kNormalColor{ 1.0f, 0.9f, 0.1f, 1.0f };
    constexpr float       kPointRadius  = 0.06f;
    constexpr float       kNormalLength = 0.6f;
}

void QueryDemo::Draw() {
    const Tako::PhysicsWorld* physics   = Tako::PhysicsWorld::GetInstance();
    Tako::LineRenderer*       lines     = Tako::LineRenderer::GetInstance();
    const Tako::Transform     world     = GetOwner()->GetWorldTransform();
    const Tako::Quaternion    rotation  = Tako::Quat::FromEuler(world.rotate);
    const Tako::Matrix4x4     axes      = Tako::Quat::ToMatrix(rotation);
    const Tako::Vector3       origin    = world.translate;
    const Tako::Vector3       direction = Tako::Mat4x4::TransformNormal(axes, { 0.0f, 0.0f, 1.0f });
    const Tako::Vector3       end       = origin + direction * maxDistance_;

    const auto drawHit = [&](const Tako::PhysicsWorld::RaycastHit& hit) {
        lines->DrawSphere(hit.point, kPointRadius, kHitColor);
        lines->DrawArrow(hit.point, hit.point + hit.normal * kNormalLength, kNormalColor);
    };

    // 重なりを調べる：範囲の形と、中に居た Actor への線
    if (query_ == Query::OverlapSphere || query_ == Query::OverlapBox || query_ == Query::OverlapCapsule) {
        std::vector<Tako::Actor*> actors;
        switch (query_) {
        case Query::OverlapSphere:  actors = physics->OverlapSphere(origin, radius_, layerMask_, hitsTriggers_); break;
        case Query::OverlapBox:     actors = physics->OverlapBox(origin, size_, rotation, layerMask_, hitsTriggers_); break;
        default:                    actors = physics->OverlapCapsule(origin, radius_, height_, rotation, layerMask_, hitsTriggers_); break;
        }
        DrawShape(origin, axes, actors.empty() ? kMissColor : kHitColor);
        for (const Tako::Actor* actor : actors) {
            lines->DrawLine(origin, actor->GetWorldPosition(), kHitColor);
        }
        return;
    }

    // レイが通る全部：端までの線と、当たった所ごとの印
    if (query_ == Query::RaycastAll) {
        const std::vector<Tako::PhysicsWorld::RaycastHit> hits = physics->RaycastAll(origin, direction, maxDistance_, layerMask_, hitsTriggers_);
        lines->DrawLine(origin, end, hits.empty() ? kMissColor : kHitColor);
        for (const Tako::PhysicsWorld::RaycastHit& hit : hits) {
            drawHit(hit);
        }
        return;
    }

    // 最初に当たる 1 つ：当たった所までの線と、そこで止まった形
    std::optional<Tako::PhysicsWorld::RaycastHit> hit;
    switch (query_) {
    case Query::SphereCast:  hit = physics->SphereCast(origin, radius_, direction, maxDistance_, layerMask_, hitsTriggers_); break;
    case Query::BoxCast:     hit = physics->BoxCast(origin, size_, rotation, direction, maxDistance_, layerMask_, hitsTriggers_); break;
    case Query::CapsuleCast: hit = physics->CapsuleCast(origin, radius_, height_, rotation, direction, maxDistance_, layerMask_, hitsTriggers_); break;
    default:                 hit = physics->Raycast(origin, direction, maxDistance_, layerMask_, hitsTriggers_); break;
    }
    if (!hit) {
        lines->DrawLine(origin, end, kMissColor);
        DrawShape(end, axes, kMissColor);
        return;
    }
    const Tako::Vector3 stopped = origin + direction * hit->distance;
    lines->DrawLine(origin, stopped, kHitColor);
    DrawShape(stopped, axes, kHitColor);
    drawHit(*hit);
}

void QueryDemo::DrawShape(const Tako::Vector3& center, const Tako::Matrix4x4& axes, const Tako::Color& color) const {
    Tako::LineRenderer* lines = Tako::LineRenderer::GetInstance();
    switch (query_) {
    case Query::SphereCast:
    case Query::OverlapSphere:
        lines->DrawSphere(center, radius_, color);
        break;
    case Query::BoxCast:
    case Query::OverlapBox:
        lines->DrawOBB(Tako::OBB(center, size_ * 0.5f, axes), color);
        break;
    case Query::CapsuleCast:
    case Query::OverlapCapsule: {
        // カプセルは、両端の球と、その中心を結ぶ線で描く（軸は、回した Y）
        const Tako::Vector3 half = Tako::Mat4x4::TransformNormal(axes, { 0.0f, 1.0f, 0.0f }) * (height_ * 0.5f - radius_);
        lines->DrawSphere(center + half, radius_, color);
        lines->DrawSphere(center - half, radius_, color);
        lines->DrawLine(center + half, center - half, color);
        break;
    }
    default:
        break;
    }
}
