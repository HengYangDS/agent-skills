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
const easeOut = Easing.bezier(0.23, 1, 0.32, 1);

export default function Home() {
  const pressed = useSharedValue(false);
  const reducedMotion = useReducedMotion();
  const feedback = useAnimatedStyle(() => {
    const down = pressed.get();
    if (reducedMotion) return { opacity: down ? 0.8 : 1 };

    const scale = down
      ? withTiming(0.97, { duration: 120, easing: easeOut })
      : withSpring(1, { duration: 400, dampingRatio: 1 });
    return { transform: [{ scale }] };
  });

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <AnimatedPressable
        onPress={() => {}}
        onPressIn={() => pressed.set(true)}
        onPressOut={() => pressed.set(false)}
        style={[{ backgroundColor: '#111', padding: 16, borderRadius: 12 }, feedback]}
      >
        <Text style={{ color: '#fff', fontSize: 18 }}>Continue</Text>
      </AnimatedPressable>
    </View>
  );
}
