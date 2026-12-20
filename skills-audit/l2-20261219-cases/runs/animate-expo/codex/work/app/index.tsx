import { View, Text, Pressable } from 'react-native';
import Animated, {
  Easing,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withSpring,
  withTiming,
} from 'react-native-reanimated';

const easeOut = Easing.bezier(0.23, 1, 0.32, 1);

export default function Home() {
  const pressed = useSharedValue(false);
  const reduceMotion = useReducedMotion();
  const feedbackStyle = useAnimatedStyle(() => {
    const isPressed = pressed.get();
    if (reduceMotion) return { opacity: isPressed ? 0.8 : 1 };

    const scale = isPressed
      ? withTiming(0.97, { duration: 120, easing: easeOut })
      : withSpring(1, { duration: 400, dampingRatio: 1, restSpeedThreshold: 0.000001 });
    return { transform: [{ scale }] };
  });

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <Pressable
        onPress={() => {}}
        onPressIn={() => pressed.set(true)}
        onPressOut={() => pressed.set(false)}
      >
        <Animated.View style={[{ backgroundColor: '#111', padding: 16, borderRadius: 12 }, feedbackStyle]}>
          <Text style={{ color: '#fff', fontSize: 18 }}>Continue</Text>
        </Animated.View>
      </Pressable>
    </View>
  );
}
