import React, { useState } from "react";
import { Layout, Menu, Tabs, Card, Row, Col, Statistic, Button, Table, message } from "antd";

const { Header, Sider, Content } = Layout;

function App() {
  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider width={200} theme="light">
        <Menu
          mode="inline"
          defaultSelectedKeys={['workflow']}
          style={{ height: "100%", borderRight: 0 }}
          items={[
            { key: 'workflow', label: "操作说明" },
            { key: 'docs', label: '帮助说明' },
            { key: 'settings', label: '系统设置' }
          ]}
        />
      </Sider>

      <Layout>
        <Header
          style={{
            background: "#fff",
            padding: '0 24px',
            fontSize: 20,
            fontWeight: 600,
            display: 'flex',
            alignItems: 'center'
          }}>React + AntD 小型数据分析仪表盘</Header>
        <Content style={{ margin: '24px', background: '#fff', padding: 24 }}>
          <Tabs
            defaultActiveKey="1"
            items={[
              {
                key: '1',
                label: 'Step 1 数据',
                children: <Step1Date />
              },
              {
                key: '2',
                label: 'Step 2 模型',
                children: <Step2Model />
              },
              {
                key: '3',
                label: 'Step 3 预测',
                children: <Step3Predict />
              }
            ]} />
        </Content>
      </Layout>

    </Layout>


  );
}

export default App;

const Step1Date = () => {
  const [rowCount, setRowCount] = useState(0)
  const [preview, setPreview] = useState([])

  const loadData = async () => {
    try {
      const res = await fetch("http://localhost:8000/data");
      const json = await res.json()

      setRowCount(json.rows || 0);
      setPreview(json.preview || []);

      message.success("已经成功加载后端数据！")
    } catch (e) {
      console.error(e);
      message.error('加载失败: 请确认后端8000端口正常启动!')
    }
  }

  const uploadCSV = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const form = new FormData();
    form.append("file", file);
    try {
      const res = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: form,
      });
      const json = await res.json();

      if (!res.ok) {
        message.error('上传失败')
        return;
      }

      message.success(`上传成功！共有$(json.rows)行数据`);
      await loadData();
    } catch (err) {
      console.error(err);
      message.error(`上传出错！请检查后端`);
    }
  }

  return (
    <>
      <Row gutter={16}>
        <Col span={12}>
          <Card title='🤣 趋势分析'>
            <Statistic
              title='样本数量' value={rowCount} />
            <div style={{ marginTop: 16 }}>
              <input type="file" accept=".csv" onChange={uploadCSV} />
            </div>

          </Card>
        </Col>

        <Col span={12}>
          <Card title='😊 历史数据'>
            <p>
              这里可以放表格、图表、描述性统计……
            </p>
            <Button onClick={loadData}>
              查看全部数据
            </Button>
          </Card>
        </Col>
      </Row>

      <Card style={{ marginTop: 24 }} title="😒 数据准备说明">
        <p>
          这里是对于Step1的说明文字，包括错误提示，操作指引等
        </p>

      </Card>

      <Card style={{ marginTop: 24 }} title="数据预览">
        <Table
          dataSource={preview}
          rowKey={(_, idx) => idx}
          columns={
            preview[0]
              ? Object.keys(preview[0]).map((col) => ({ title: col, dataIndex: col }))
              : []
          }
        />
      </Card>
    </>
  );
}

const Step2Model = () => {
  return (
    <Card title='😘 模型训练'>
      <p>这里放表单，参数选择，模型介绍等</p>
      <Button type="primary">
        开始训练模型……
      </Button>
    </Card>
  )
}

const Step3Predict = () => {
  return (
    <Card title='😁 预测结果'>
      <Statistic title='预测值' value={97.2} precision={2} />
      <Button type="primary" style={{ marginTop: 16 }}>
        导出预测报告
      </Button>
    </Card>
  )
}