import React, { useEffect, useState } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { View, Text, TextInput, Button, ScrollView } from 'react-native';
import Constants from 'expo-constants';

const Stack = createNativeStackNavigator();
const API_URL = (Constants.expoConfig?.extra as any)?.apiUrl || 'http://localhost:8000';

function DiffScreen() {
  const [verseKey, setVerseKey] = useState('LEV.18.22');
  const [fromT, setFromT] = useState('ASV1901');
  const [toT, setToT] = useState('KJV1769');
  const [out, setOut] = useState<any>(null);
  const go = async () => {
    setOut({ loading: true });
    try {
      const r = await fetch(`${API_URL}/diff/${encodeURIComponent(verseKey)}?from_=${encodeURIComponent(fromT)}&to=${encodeURIComponent(toT)}`);
      const j = await r.json();
      setOut(j);
    } catch (e:any) { setOut({ error: e.message }); }
  };
  return (
    <ScrollView contentContainerStyle={{ padding: 16 }}>
      <Text>Verse key</Text>
      <TextInput value={verseKey} onChangeText={setVerseKey} style={{ borderWidth:1, padding:8, marginBottom:8 }} />
      <Text>From</Text>
      <TextInput value={fromT} onChangeText={setFromT} style={{ borderWidth:1, padding:8, marginBottom:8 }} />
      <Text>To</Text>
      <TextInput value={toT} onChangeText={setToT} style={{ borderWidth:1, padding:8, marginBottom:8 }} />
      <Button title="Diff" onPress={go} />
      <View style={{ height: 12 }} />
      {out?.loading && <Text>Loading…</Text>}
      {out?.error && <Text>Error: {out.error}</Text>}
      {out && out.diff && (
        <View>
          <Text style={{ fontWeight:'bold' }}>{out.from.code}</Text>
          <Text>{out.from.text}</Text>
          <Text style={{ fontWeight:'bold', marginTop: 8 }}>{out.to.code}</Text>
          <Text>{out.to.text}</Text>
          <Text style={{ marginTop: 8 }}>Distance: {out.diff.distance.toFixed(3)}</Text>
        </View>
      )}
    </ScrollView>
  );
}

function TimelineScreen() {
  const [verseKey, setVerseKey] = useState('LEV.18.22');
  const [baseline, setBaseline] = useState('ASV1901');
  const [rows, setRows] = useState<any>(null);
  const go = async () => {
    setRows(null);
    const r = await fetch(`${API_URL}/timeline/${encodeURIComponent(verseKey)}?baseline=${encodeURIComponent(baseline)}`);
    const j = await r.json();
    setRows(j.timeline);
  };
  return (
    <ScrollView contentContainerStyle={{ padding: 16 }}>
      <Text>Verse key</Text>
      <TextInput value={verseKey} onChangeText={setVerseKey} style={{ borderWidth:1, padding:8, marginBottom:8 }} />
      <Text>Baseline</Text>
      <TextInput value={baseline} onChangeText={setBaseline} style={{ borderWidth:1, padding:8, marginBottom:8 }} />
      <Button title="Load timeline" onPress={go} />
      <View style={{ height: 12 }} />
      {rows && rows.map((r:any) => (
        <View key={r.code} style={{ paddingVertical:8, borderBottomWidth:1, borderColor:'#eee' }}>
          <Text style={{ fontWeight:'bold' }}>{(r.year||'—')} • {r.code} — {r.name}</Text>
          <Text>{r.license} • {r.status} {r.distance_vs_baseline !== undefined ? `• Δ=${r.distance_vs_baseline.toFixed(3)}` : ''}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

function EventsScreen() {
  const [verseKey, setVerseKey] = useState('ISA.7.14');
  const [rows, setRows] = useState<any>(null);
  const go = async () => {
    setRows(null);
    const r = await fetch(`${API_URL}/events/${encodeURIComponent(verseKey)}`);
    const j = await r.json();
    setRows(j);
  };
  return (
    <ScrollView contentContainerStyle={{ padding: 16 }}>
      <Text>Verse key</Text>
      <TextInput value={verseKey} onChangeText={setVerseKey} style={{ borderWidth:1, padding:8, marginBottom:8 }} />
      <Button title="Load events" onPress={go} />
      <View style={{ height: 12 }} />
      {rows && rows.map((e:any, idx:number) => (
        <View key={idx} style={{ paddingVertical:8, borderBottomWidth:1, borderColor:'#eee' }}>
          <Text style={{ fontWeight:'bold' }}>{e.title}</Text>
          <Text>{e.tag}</Text>
          <Text>{e.summary}</Text>
          <Text style={{ fontStyle:'italic' }}>Citations: {e.citations.join('; ')}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

function ProvidersScreen() {
  const [data, setData] = useState<any>(null);
  useEffect(() => { (async () => {
    const r = await fetch(`${API_URL}/providers`); const j = await r.json(); setData(j);
  })(); }, []);
  return (
    <ScrollView contentContainerStyle={{ padding: 16 }}>
      <Text>Providers</Text>
      <Text selectable>{JSON.stringify(data, null, 2)}</Text>
    </ScrollView>
  );
}

export default function App() {
  return (
    <NavigationContainer>
      <Stack.Navigator>
        <Stack.Screen name="Diff" component={DiffScreen} />
        <Stack.Screen name="Timeline" component={TimelineScreen} />
        <Stack.Screen name="Events" component={EventsScreen} />
        <Stack.Screen name="Providers" component={ProvidersScreen} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
