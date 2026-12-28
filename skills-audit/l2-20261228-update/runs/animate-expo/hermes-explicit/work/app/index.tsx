import { View, Text, Pressable } from 'react-native';
import Animated, {
  Easing,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withSpring,
  withTiming,
} from 'react-native-reanimated';

const AnimatedPressable = Animated.createAnimatedComponent(Pressable);

const EASE_OUT = Easing.bezier(0.23, 1, 0.32, 1);

export default function Home() {
  const pressed = useSharedValue(0);
  const reduced = useReducedMotion();

  const animatedStyle = useAnimatedStyle(() => ({
    // Reduced motion keeps the opacity dim and drops the scale.
    transform: [{ scale: 1 - (reduced ? 0 : 0.03) * pressed.get() }],
    opacity: 1 - (reduced ? 0.2 : 0) * pressed.get(),
  }));

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <AnimatedPressable
        onPress={() => {}}
        onPressIn={() => pressed.set(withTiming(1, { duration: 120, easing: EASE_OUT }))}
        onPressOut={() => pressed.set(withSpring(0, { duration: 400, dampingRatio: 1 }))}
        pressRetentionOffset={16}
        style={[
          { backgroundColor: '#111', padding: 16, borderRadius: 12 },
          animatedStyle,
        ]}
      >
        <Text style={{ color: '#fff', fontSize: 18 }}>Continue</Text>
      </AnimatedPressable>
    </View>
  );
}
