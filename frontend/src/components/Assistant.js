import React, { useState } from 'react';
import { askAssistant } from '../services/api';
import { TextField, Button, Box, Paper, Typography } from '@mui/material';

const Assistant = () => {
  const [messages, setMessages] = useState([{ sender: 'assistant', text: "How can I help you today?" }]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = { sender: 'user', text: input };
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);
    setInput('');

    const response = await askAssistant(input);
    const assistantMessage = { sender: 'assistant', text: response.answer };
    setMessages(prev => [...prev, userMessage, assistantMessage]);
    setIsLoading(false);
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <Typography id="assistant-modal-title" variant="h6" component="h2" align="center" gutterBottom>
        AI Assistant
      </Typography>
      <Paper variant="outlined" sx={{ flexGrow: 1, overflow: 'auto', p: 2, mb: 2, display: 'flex', flexDirection: 'column' }}>
        {messages.map((msg, index) => (
          <Box key={index} sx={{
            mb: 1,
            display: 'flex',
            justifyContent: msg.sender === 'user' ? 'flex-end' : 'flex-start',
          }}>
            <Paper elevation={1} sx={{
              p: 1.5,
              borderRadius: 4,
              bgcolor: msg.sender === 'user' ? 'primary.main' : 'background.default',
              color: msg.sender === 'user' ? 'primary.contrastText' : 'text.primary',
              maxWidth: '80%'
            }}>
              <Typography variant="body2">{msg.text}</Typography>
            </Paper>
          </Box>
        ))}
        {isLoading && <Typography sx={{ fontStyle: 'italic', textAlign: 'left' }}>Thinking...</Typography>}
      </Paper>
      <Box component="form" onSubmit={handleSubmit} sx={{ display: 'flex', gap: 1 }}>
        <TextField
          fullWidth
          size="small"
          variant="outlined"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question..."
          disabled={isLoading}
        />
        <Button type="submit" variant="contained" disabled={isLoading}>Send</Button>
      </Box>
    </Box>
  );
};

export default Assistant;