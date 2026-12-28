import { View, Text, Pressable } from 'react-native';
import Animated, { useSharedValue, useAnimatedStyle, withSpring } from 'react-native-reanimated';

export default function Home() {
  const scale = useSharedValue(1);
  const animatedStyle = useAnimatedStyle(() => ({ transform: [{ scale: scale.value }] }));

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <Animated.View style={animatedStyle}>
        <Pressable
          onPress={() => {}}
          onPressIn={() => { scale.value = withSpring(0.95); }}
          onPressOut={() => { scale.value = withSpring(1); }}
          style={{ backgroundColor: '#111', padding: 16, borderRadius: 12 }}
        >
          <Text style={{ color: '#fff', fontSize: 18 }}>Continue</Text>
        </Pressable>
      </Animated.View>
    </View>
  );
}
