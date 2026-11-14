// Script/ComponentSamples.cpp
#include "ComponentSamples.h"
#include "Actor.h"
#include "AudioSourceComponent.h"
#include "BaseScene.h"
#include "BehaviorTree.h"
#include "BehaviorTreeComponent.h"
#include "CameraComponent.h"
#include "ColliderComponent.h"
#include "EmitterManager.h"
#include "GPUParticleEmitter.h"
#include "Logger.h"
#include "MeshComponent.h"
#include "Object3d.h"
#include "ParticleSystemComponent.h"
#include "SceneManager.h"
#include "ScriptComponent.h"
#include "UILayout.h"
#include "UILayoutComponent.h"

#include <json.hpp>

#include <cstdint>
#include <memory>
#include <numbers>
#include <string>

void ComponentSamples::BeginPlay() {
    UseMesh();
    UseCollider();
    UseAudio();
    UseParticle();
    UseUI();
    UseBehaviorTree();
    UseCamera();
    UseScript();
}

void ComponentSamples::UseMesh() {
    Tako::MeshComponent* mesh = GetOwner()->GetComponent<Tako::MeshComponent>();
    if (!mesh) {
        return;
    }
    // 見た目だけを Actor からずらす（Actor の位置と当たり判定は動かない）
    mesh->SetOffset({ { 1.0f, 1.0f, 1.0f }, {}, { 0.0f, 0.5f, 0.0f } });
    mesh->SetVisible(true);
    // 描画物（Object3d）を取って、色を変える
    if (Tako::Object3d* object = mesh->GetObject3d()) {
        object->SetMaterialColor(Tako::Color(1.0f, 0.3f, 0.3f));
    }
}

void ComponentSamples::UseCollider() {
    Tako::ColliderComponent* collider = GetOwner()->GetComponent<Tako::ColliderComponent>();
    if (!collider) {
        return;
    }
    // 形を実行中に変える（Sphere なら半径、Box なら全長）
    collider->SetRadius(2.0f);
    collider->SetOffset({ 0.0f, 1.0f, 0.0f });
    // 当たり判定を一時的に止める（攻撃の間だけ当てる、などに使う）
    collider->SetActive(false);
}

void ComponentSamples::UseAudio() {
    if (Tako::AudioSourceComponent* audio = GetOwner()->GetComponent<Tako::AudioSourceComponent>()) {
        // 最初から鳴らす（鳴っていれば、止めてから）
        audio->Play();
    }
}

void ComponentSamples::UseParticle() {
    Tako::ParticleSystemComponent* particle = GetOwner()->GetComponent<Tako::ParticleSystemComponent>();
    if (!particle) {
        return;
    }
    // 出す・止める
    particle->SetActive(true);
    // 今の位置にエミッターの写しを作り、0.5 秒だけ出す（爆発など、1 回きりの演出）
    particle->EmitTemporary(0.5f);
    // エミッターそのものを取って、数や頻度を変える
    if (const std::shared_ptr<Tako::GPUParticleEmitter> emitter = particle->GetEmitter()) {
        emitter->SetParticleCount(64);
        emitter->SetFrequency(0.1f);
    }
    // Emitter Name を付けたエミッターは、シーンの EmitterManager から名前で操作できる
    Tako::EmitterManager& emitters = GetOwner()->GetScene()->GetEmitterManager();
    if (emitters.HasEmitter("Explosion")) {
        emitters.SetEmitterActive("Explosion", true);
    }
}

void ComponentSamples::UseUI() {
    Tako::UILayoutComponent* ui = GetOwner()->GetComponent<Tako::UILayoutComponent>();
    if (!ui) {
        return;
    }
    // 要素は、UI Editor で付けた名前で指す。無い名前を渡しても、何も起きない
    Tako::UILayout& layout = ui->GetLayout();
    const int32_t score = Tako::SceneManager::GetInstance()->GetSessionData().value("score", 0);
    layout.SetText("ScoreText", "Score: " + std::to_string(score));
    layout.SetVisible("PausePanel", false);
    layout.SetColor("StartButton", { 1.0f, 0.8f, 0.2f, 1.0f });
    // Animation Editor で作ったクリップを、要素に再生する
    layout.GetAnimator().Play("PopScale", "StartButton");
}

void ComponentSamples::UseBehaviorTree() {
    Tako::BehaviorTreeComponent* behavior = GetOwner()->GetComponent<Tako::BehaviorTreeComponent>();
    if (!behavior) {
        return;
    }
    // ツリーのノードと値をやり取りする入れ物（Blackboard）に、値を入れる
    Tako::BTBlackboard* blackboard = behavior->GetTree().GetBlackboard();
    blackboard->SetFloat("attackRange", 3.0f);
    blackboard->SetVector3("home", GetOwner()->GetWorldPosition());
}

void ComponentSamples::UseCamera() {
    if (Tako::CameraComponent* camera = GetOwner()->GetComponent<Tako::CameraComponent>()) {
        // 縦の視野角（ラジアン）
        camera->SetFovY(std::numbers::pi_v<float> / 3.0f);
    }
}

void ComponentSamples::UseScript() {
    // Script コンポーネントから、中のスクリプトの型名を取る
    if (Tako::ScriptComponent* component = GetOwner()->GetComponent<Tako::ScriptComponent>()) {
        Tako::Logger::Log("script: %s\n", component->GetScriptName().c_str());
    }
}
