
bool clean_heads(Stack *self) {
  for(unsigned i=0;i<self->heads.size;i++){
    ++head_checks;
    StackHead *head=array_get(&self->heads,i);
    if(head->node->node_count < head->node_count_at_last_error)return false;
  }
  return true;
}

