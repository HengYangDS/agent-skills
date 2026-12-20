import { View, Text, Pressable } from 'react-native';
import Animated, {
  useSharedValue,
  useAnimatedStyle,
  withSpring,
  withTiming,
  ReduceMotion,
  Easing,
} from 'react-native-reanimated';

const PRESS_SCALE = 0.97;
const EASE_OUT = Easing.bezier(0.23, 1, 0.32, 1);

export default function Home() {
  const scale = useSharedValue(1);
  const animatedStyle = useAnimatedStyle(() => ({
    transform: [{ scale: scale.get() }],
  }));

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <Pressable
        onPress={() => {}}
        onPressIn={() => {
          scale.set(
            withTiming(PRESS_SCALE, {
              duration: 120,
              easing: EASE_OUT,
              reduceMotion: ReduceMotion.System,
            }),
          );
        }}
        onPressOut={() => {
          scale.set(
            withSpring(1, {
              duration: 400,
              dampingRatio: 1,
              reduceMotion: ReduceMotion.System,
            }),
          );
        }}
        pressRetentionOffset={16}
      >
        <Animated.View
          style={[
            { backgroundColor: '#111', padding: 16, borderRadius: 12 },
            animatedStyle,
          ]}
        >
          <Text style={{ color: '#fff', fontSize: 18 }}>Continue</Text>
        </Animated.View>
      </Pressable>
    </View>
  );
}
