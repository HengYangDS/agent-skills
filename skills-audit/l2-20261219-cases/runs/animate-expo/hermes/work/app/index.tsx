import { View, Text, Pressable } from 'react-native';
import Animated, {
  useSharedValue,
  useAnimatedStyle,
  withSpring,
  withTiming,
  ReduceMotion,
} from 'react-native-reanimated';

export default function Home() {
  const scale = useSharedValue(1);
  const scaleStyle = useAnimatedStyle(() => ({ transform: [{ scale: scale.get() }] }));

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <Pressable
        onPress={() => {}}
        onPressIn={() =>
          scale.set(withTiming(0.97, { duration: 120, reduceMotion: ReduceMotion.System }))
        }
        onPressOut={() =>
          scale.set(
            withSpring(1, { duration: 400, dampingRatio: 1, reduceMotion: ReduceMotion.System })
          )
        }
        pressRetentionOffset={16}
      >
        <Animated.View
          style={[{ backgroundColor: '#111', padding: 16, borderRadius: 12 }, scaleStyle]}
        >
          <Text style={{ color: '#fff', fontSize: 18 }}>Continue</Text>
        </Animated.View>
      </Pressable>
    </View>
  );
}
