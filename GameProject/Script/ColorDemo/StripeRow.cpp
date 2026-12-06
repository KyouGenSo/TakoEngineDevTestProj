#include "StripeRow.h"
#include "Actor.h"
#include "Decal.h"
#include "InstancedObject3d.h"
#include "LineRenderer.h"

#include <numbers>

namespace {
    constexpr float kDecalDepth = 0.5f;  // 投影する箱の奥行き（Actor の z の前後に半分ずつ）
}

StripeRow::StripeRow() = default;

StripeRow::~StripeRow() = default;

void StripeRow::Draw() {
    if (colors_.empty()) {
        return;
    }
    // ponytail: Actor の回転は見ない（段は -Z を向いて立てる前提）。回すなら GetWorldMatrix で角を変換する
    const Tako::Transform world = GetOwner()->GetWorldTransform();
    switch (kind_) {
    case Kind::Line:
        DrawLines(world);
        break;
    case Kind::Decal:
        DrawDecals(world);
        break;
    case Kind::Instanced:
        DrawInstanced(world);
        break;
    }
}

void StripeRow::DrawLines(const Tako::Transform& world) const {
    Tako::LineRenderer* lines = Tako::LineRenderer::GetInstance();
    for (size_t i = 0; i < colors_.size(); ++i) {
        const Tako::Transform rect   = StripeRect(world, i);
        const float           left   = rect.translate.x - rect.scale.x * 0.5f;
        const float           right  = rect.translate.x + rect.scale.x * 0.5f;
        const float           bottom = rect.translate.y - rect.scale.y * 0.5f;
        for (int32_t j = 0; j < linesPerStripe_; ++j) {
            const float y = bottom + rect.scale.y * (static_cast<float>(j) + 0.5f) / static_cast<float>(linesPerStripe_);
            lines->DrawLine({ left, y, rect.translate.z }, { right, y, rect.translate.z }, colors_[i]);
        }
    }
}

void StripeRow::DrawDecals(const Tako::Transform& world) {
    while (decals_.size() < colors_.size()) {
        std::unique_ptr<Tako::Decal>& decal = decals_.emplace_back(std::make_unique<Tako::Decal>());
        decal->Initialize();
        decal->SetShape(Tako::DecalShape::Rectangle);
        decal->SetEdgeSoftness(0.0f);
    }
    decals_.resize(colors_.size());
    for (size_t i = 0; i < decals_.size(); ++i) {
        const Tako::Transform rect = StripeRect(world, i);
        // デカールは箱の local Y の向きへ投影し、local XZ で形を決める。X を 90° 回して、奥（Z）の面へ投影する
        decals_[i]->SetRotate({ std::numbers::pi_v<float> * 0.5f, 0.0f, 0.0f });
        decals_[i]->SetTranslate(rect.translate);
        decals_[i]->SetScale({ rect.scale.x, kDecalDepth, rect.scale.y });
        decals_[i]->SetColor(colors_[i]);
    }
}

void StripeRow::DrawInstanced(const Tako::Transform& world) {
    if (!instanced_) {
        instanced_ = std::make_unique<Tako::InstancedObject3d>();
        instanced_->Initialize("ColorDemo/plane.obj");
        instanced_->SetEnableLighting(false);
    }
    if (instanceIds_.size() != colors_.size()) {
        instanced_->ClearAllInstances();
        instanceIds_.clear();
        for (size_t i = 0; i < colors_.size(); ++i) {
            instanceIds_.push_back(instanced_->AddInstance(StripeRect(world, i), colors_[i]));
        }
    }
    for (size_t i = 0; i < instanceIds_.size(); ++i) {
        instanced_->UpdateInstance(instanceIds_[i], StripeRect(world, i));
        instanced_->UpdateInstanceColor(instanceIds_[i], colors_[i]);
    }
    instanced_->Update();
    instanced_->Draw();
}

Tako::Transform StripeRow::StripeRect(const Tako::Transform& world, size_t index) const {
    const float width = world.scale.x / static_cast<float>(colors_.size());
    const float x     = world.translate.x - world.scale.x * 0.5f + width * (static_cast<float>(index) + 0.5f);
    return { { width, world.scale.y, 1.0f }, {}, { x, world.translate.y, world.translate.z } };
}
