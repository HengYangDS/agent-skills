import { Composition } from 'remotion';
import { Title } from './Title';
export const Root = () => <Composition id="Title" component={Title} durationInFrames={150} fps={30} width={1920} height={1080} />;
