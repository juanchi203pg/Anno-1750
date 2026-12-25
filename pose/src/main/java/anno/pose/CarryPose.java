package anno.pose.mixin;

import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(HumanoidModel.class)
abstract class CarryPose {
    @Inject(method="setupAnim(Lnet/minecraft/world/entity/LivingEntity;FFFFF)V", at=@At("TAIL"), require=1)
    private void anno1750$carry(LivingEntity entity, float stride, float amount,
            float age, float yaw, float pitch, CallbackInfo ci) {
        if (!(entity instanceof Player p) || p.isUsingItem() || p.swinging ||
            p.isVisuallySwimming() || p.isFallFlying() || p.isSleeping() ||
            !p.getOffhandItem().isEmpty() || p.isPassenger()) return;
        String id = BuiltInRegistries.ITEM.getKey(p.getMainHandItem().getItem()).toString();
        if (!id.equals("minecraft:crossbow") && !id.equals("blackpowder:musket")
            && !id.equals("blackpowder:matchlock_musket")) return;
        HumanoidModel<?> model = (HumanoidModel<?>)(Object)this;
        boolean right = p.getMainArm() == HumanoidArm.RIGHT;
        var pose = right ? model.rightArmPose : model.leftArmPose;
        // Leave the native AIM, RELOAD and CROSSBOW_CHARGE poses alone.
        if (pose != HumanoidModel.ArmPose.ITEM && pose != HumanoidModel.ArmPose.CROSSBOW_HOLD) return;
        ModelPart grip = right ? model.rightArm : model.leftArm;
        ModelPart support = right ? model.leftArm : model.rightArm;
        float side = right ? 1 : -1;
        float lift = p.isCrouching() ? 0.16f : 0;
        grip.xRot = -1.02f + lift;
        grip.yRot = -0.32f * side;
        support.xRot = -1.22f + lift;
        support.yRot = 0.64f * side;
    }
}
