import { View } from "react-native";
import { CopilotKitProvider } from "@copilotkit/react-native/headless";
import { MeetingRequestPanel } from "./src/MeetingRequestPanel";
import { ChatScreen } from "./src/ChatScreen";

const runtimeUrl = "http://10.0.2.2:8342/hitl-headless/api/copilotkit"; // CHANGED: emulator host 10.0.2.2 and harness port (doc: localhost:8200; "See the quickstart for emulator and device hosts")

export default function App() {
  return (
    <CopilotKitProvider runtimeUrl={runtimeUrl}>
      <View style={{ flex: 1 }}>
        <MeetingRequestPanel />
        <ChatScreen />
      </View>
    </CopilotKitProvider>
  );
}
