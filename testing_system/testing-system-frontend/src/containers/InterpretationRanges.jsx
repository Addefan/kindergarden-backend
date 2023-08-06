import React, {Fragment, useState} from 'react';
import {Button, Card, Col, Container, Form, Row} from "react-bootstrap";

export const InterpretationRanges = () => {
  const emptyRange = {from: '', to: '', adaptive_text: '', isEditing: true, id: Date.now()}
  const [ranges, setRanges] = useState([emptyRange]);

  const addNewRange = () => {
    setRanges([...ranges, {...emptyRange, id: Date.now()}]);
  }

  return (
    <>
      <Container className="d-flex flex-column align-items-center mb-5 mt-5">
        <Card className="d-flex flex-column p-sm-3 gap-2 w-100">
          <Form>
            <Row className='gap-0'>
              <Col className='w-10'>Балл от</Col>
              <Col>Балл до</Col>
              <Col>Формулировка</Col>
            </Row>
            {ranges.map(range => (
              <Fragment key={range.id}>
                <Row>
                  <Col className='p-0'>
                    <Form.Control
                      className='border-radius-right-0'
                      as='input'
                      required
                      type='number'
                      placeholder='Балл от'
                      value={range.from}
                      onChange={(e) => {
                        const updatedRange = {...range, from: e.target.value};
                        const updatedRanges = ranges.map(r =>
                          r.id === range.id ? updatedRange : r
                        )
                        setRanges(updatedRanges)
                      }}
                    >
                    </Form.Control>
                  </Col>
                  <Col className='p-0'>
                    <Form.Control
                      className='border-radius-left-0 border-radius-right-0'
                      as='input'
                      required
                      type='number'
                      placeholder='Балл до'
                      value={range.to}
                      onChange={(e) => {
                        const updatedRange = {...range, to: e.target.value};
                        const updatedRanges = ranges.map(r =>
                          r.id === range.id ? updatedRange : r
                        )
                        setRanges(updatedRanges)
                      }}
                    >
                    </Form.Control>
                  </Col>
                  <Col className='p-0'>
                    <Form.Control
                      as='textarea'
                      required
                      placeholder='Формулировка'
                      value={range.adaptive_text}
                      onChange={(e) => {
                        const updatedRange = {...range, adaptive_text: e.target.value};
                        const updatedRanges = ranges.map(r =>
                          r.id === range.id ? updatedRange : r
                        )
                        setRanges(updatedRanges)
                      }}
                    >
                    </Form.Control>
                  </Col>

                </Row>
              </Fragment>
            ))}
          </Form>
          <Button onClick={addNewRange}>Добавить диапазон значений</Button>
        </Card>
      </Container>
    </>
  )
}
