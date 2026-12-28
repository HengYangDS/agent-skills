import { View, Text, Pressable, StyleSheet } from 'react-native';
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
  const reduced = useReducedMotion();
  const scale = useSharedValue(1);
  const opacity = useSharedValue(1);

  const animatedStyle = useAnimatedStyle(() => ({
    transform: [{ scale: scale.get() }],
    opacity: opacity.get(),
  }));

  const pressIn = () => {
    if (reduced) {
      opacity.set(withTiming(0.8, { duration: 120, easing: EASE_OUT }));
    } else {
      scale.set(withTiming(0.97, { duration: 120, easing: EASE_OUT }));
    }
  };

  const pressOut = () => {
    opacity.set(withTiming(1, { duration: 120, easing: EASE_OUT }));
    scale.set(withSpring(1, { duration: 400, dampingRatio: 1 }));
  };

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <AnimatedPressable
        onPress={() => {}}
        onPressIn={pressIn}
        onPressOut={pressOut}
        pressRetentionOffset={16}
        style={[styles.button, animatedStyle]}
      >
        <Text style={{ color: '#fff', fontSize: 18 }}>Continue</Text>
      </AnimatedPressable>
    </View>
  );
}

const styles = StyleSheet.create({
  button: { backgroundColor: '#111', padding: 16, borderRadius: 12 },
});
